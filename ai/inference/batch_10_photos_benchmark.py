"""Batch real-inference benchmark on ALL 10 Vietnamese meal photos across 4 Apache-2.0 models.

Models evaluated (all real local CPU inference via ai/.venv, zero fabricated outputs):
1. VietTung04/vit-l-16-food-classifier  (38 VN dish classes, ViT-L-16)
2. nateraw/food                         (101 global classes, ViT-Base)
3. IDEA-Research/grounding-dino-tiny    (zero-shot multi-object BBox detector)
4. depth-anything/Depth-Anything-V2-Small-hf (monocular relative depth)

Writes `ai/evaluation/batch_10_photos_benchmark.json` and prints a clean comparison matrix.
"""

from __future__ import annotations

import json
import sys
import time
from decimal import Decimal
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import (
    AutoImageProcessor,
    AutoModelForDepthEstimation,
    AutoModelForImageClassification,
    AutoModelForZeroShotObjectDetection,
    AutoProcessor,
)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.portion_estimator import estimate_by_serving_prior

DEMO_DIR = ROOT / "datasets" / "demo_samples"
SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
LABEL_MAP_PATH = ROOT / "backend" / "app" / "data" / "hf_viet_label_map.json"
OUT_JSON = ROOT / "ai" / "evaluation" / "batch_10_photos_benchmark.json"

GROUND_TRUTH: dict[str, dict] = {
    "com_tam_suon_trung.jpg": {"in_taxonomy": True, "expected_id": "vn_com_tam_suon_trung", "note": "Cơm tấm sườn trứng"},
    "mi_quang.jpg": {"in_taxonomy": True, "expected_id": "vn_mi_quang", "note": "Mì Quảng"},
    "pho_bo.jpg": {"in_taxonomy": True, "expected_id": "vn_pho_bo", "note": "Phở bò"},
    "bun_bo_hue.jpg": {"in_taxonomy": True, "expected_id": "vn_bun_bo_hue", "note": "Bún bò Huế"},
    "banh_mi_caphe.jpg": {"in_taxonomy": True, "expected_id": "vn_banh_mi_thit", "note": "Bánh mì + Cà phê sữa đá (multi-item!)"},
    "banh_xeo.jpg": {"in_taxonomy": True, "expected_id": "vn_banh_xeo", "note": "Bánh xèo"},
    "goi_cuon.jpg": {"in_taxonomy": True, "expected_id": "vn_goi_cuon", "note": "Gỏi cuốn"},
    "bun_dau_mam_tom.jpg": {"in_taxonomy": True, "expected_id": "vn_bun_dau_mam_tom", "note": "Bún đậu mắm tôm"},
    "com_ga_tra_sua.jpg": {"in_taxonomy": False, "expected_id": "vn_com_ga", "note": "OOD: Cơm gà + Trà sữa"},
    "trai_cay_nhiet_doi.jpg": {"in_taxonomy": False, "expected_id": None, "note": "OOD: Đĩa trái cây nhiệt đới (sầu riêng/xoài/thanh long/dưa hấu)"},
}

DINO_TEXT_PROMPT = (
    "rice. noodles. broth soup. grilled pork. boiled pork. beef. shrimp. chicken. "
    "fried egg. boiled egg. tofu. spring roll. baguette sandwich. crispy crepe. "
    "rice cracker. herbs. cucumber. tomato. sauce bowl. milk tea cup. coffee glass. "
    "durian. mango. dragon fruit. watermelon. peanuts."
)


def main() -> None:
    seed_foods = {f["food_id"]: f for f in json.loads(SEED_PATH.read_text(encoding="utf-8"))["foods"]}
    label_map = json.loads(LABEL_MAP_PATH.read_text(encoding="utf-8"))["labels"]

    images = sorted(p for p in DEMO_DIR.glob("*.jpg") if p.name in GROUND_TRUTH)
    print(f"Found {len(images)} test photos: {[p.name for p in images]}")
    pil_cache = {p.name: Image.open(p).convert("RGB") for p in images}

    report: dict = {"images_count": len(images), "images": [p.name for p in images], "per_image": {}}
    for p in images:
        report["per_image"][p.name] = {"ground_truth": GROUND_TRUTH[p.name]}

    # 1. VietTung04 ViT-L-16 (38 VN classes)
    print("\n--- [1/4] VietTung04/vit-l-16-food-classifier ---")
    t0 = time.perf_counter()
    vn_id = "VietTung04/vit-l-16-food-classifier"
    vn_proc = AutoImageProcessor.from_pretrained(vn_id)
    vn_model = AutoModelForImageClassification.from_pretrained(vn_id).eval()
    vn_load = round(time.perf_counter() - t0, 2)
    in_tax_total = 0
    in_tax_top1 = 0
    in_tax_top3 = 0
    for p in images:
        img = pil_cache[p.name]
        ti = time.perf_counter()
        inputs = vn_proc(images=img, return_tensors="pt")
        with torch.no_grad():
            probs = torch.softmax(vn_model(**inputs).logits[0], dim=-1)
        top_vals, top_idxs = torch.topk(probs, 3)
        lat = round((time.perf_counter() - ti) * 1000, 1)
        top3 = []
        for val, idx in zip(top_vals.tolist(), top_idxs.tolist(), strict=True):
            raw_lbl = vn_model.config.id2label[idx]
            mapped = label_map.get(raw_lbl.lower().replace("_", " "), [raw_lbl, None])
            top3.append({"raw_label": raw_lbl, "name_vi": mapped[0], "food_id": mapped[1], "prob": round(val, 4)})
        gt = GROUND_TRUTH[p.name]
        top1_ok = gt["in_taxonomy"] and top3[0]["food_id"] == gt["expected_id"]
        top3_ok = gt["in_taxonomy"] and any(t["food_id"] == gt["expected_id"] for t in top3)
        if gt["in_taxonomy"]:
            in_tax_total += 1
            if top1_ok:
                in_tax_top1 += 1
            if top3_ok:
                in_tax_top3 += 1
        # Deterministic kcal from portion_estimator + seed catalog
        fid = top3[0]["food_id"]
        det_kcal = None
        det_g = None
        if fid and fid in seed_foods:
            pe = estimate_by_serving_prior(seed_foods[fid]["name_vi"])
            det_g = float(pe.estimated_weight_g)
            det_kcal = float(round(Decimal(str(seed_foods[fid]["calories_kcal"])) * pe.estimated_weight_g / Decimal(100), 1))
        report["per_image"][p.name]["vn_vit"] = {
            "latency_ms": lat, "top1_ok": top1_ok, "top3_ok": top3_ok,
            "top3": top3, "det_prior_g": det_g, "det_kcal": det_kcal,
        }
        status_tag = ("OK" if top1_ok else ("TOP3" if top3_ok else "MISS")) if gt["in_taxonomy"] else "OOD"
        print(f"  [{status_tag:4s}] {p.name:24s} -> {top3[0]['name_vi']} ({top3[0]['prob']*100:5.1f}%) | {det_kcal} kcal ({det_g}g) | {lat} ms")
    report["summary_vn_vit"] = {"load_s": vn_load, "in_taxonomy_top1": f"{in_tax_top1}/{in_tax_total}", "in_taxonomy_top3": f"{in_tax_top3}/{in_tax_total}"}
    del vn_model, vn_proc

    # 2. nateraw/food (Food-101 ViT-Base)
    print("\n--- [2/4] nateraw/food (Food-101) ---")
    t0 = time.perf_counter()
    f1_id = "nateraw/food"
    f1_proc = AutoImageProcessor.from_pretrained(f1_id)
    f1_model = AutoModelForImageClassification.from_pretrained(f1_id).eval()
    f1_load = round(time.perf_counter() - t0, 2)
    for p in images:
        img = pil_cache[p.name]
        ti = time.perf_counter()
        inputs = f1_proc(images=img, return_tensors="pt")
        with torch.no_grad():
            probs = torch.softmax(f1_model(**inputs).logits[0], dim=-1)
        top_vals, top_idxs = torch.topk(probs, 3)
        lat = round((time.perf_counter() - ti) * 1000, 1)
        top3 = [{"label": f1_model.config.id2label[i], "prob": round(v, 4)} for v, i in zip(top_vals.tolist(), top_idxs.tolist(), strict=True)]
        report["per_image"][p.name]["food101"] = {"latency_ms": lat, "top3": top3}
        print(f"  {p.name:24s} -> {top3[0]['label']} ({top3[0]['prob']*100:5.1f}%) | {lat} ms")
    report["summary_food101"] = {"load_s": f1_load}
    del f1_model, f1_proc

    # 3. Grounding DINO Tiny (zero-shot multi-object detection)
    print("\n--- [3/4] IDEA-Research/grounding-dino-tiny ---")
    t0 = time.perf_counter()
    gd_id = "IDEA-Research/grounding-dino-tiny"
    gd_proc = AutoProcessor.from_pretrained(gd_id)
    gd_model = AutoModelForZeroShotObjectDetection.from_pretrained(gd_id).eval()
    gd_load = round(time.perf_counter() - t0, 2)
    for p in images:
        img = pil_cache[p.name]
        ti = time.perf_counter()
        inputs = gd_proc(images=img, text=DINO_TEXT_PROMPT, return_tensors="pt")
        with torch.no_grad():
            outputs = gd_model(**inputs)
        res = gd_proc.post_process_grounded_object_detection(
            outputs, inputs.input_ids, threshold=0.30, text_threshold=0.25, target_sizes=[img.size[::-1]]
        )[0]
        lat = round((time.perf_counter() - ti) * 1000, 1)
        dets = sorted(
            [
                {"label": str(lbl), "score": round(float(sc), 4)}
                for lbl, sc in zip(res["labels"], res["scores"], strict=True)
            ],
            key=lambda x: -x["score"],
        )
        uniq = []
        seen = set()
        for d in dets:
            if d["label"] not in seen:
                uniq.append(f"{d['label']}({int(d['score']*100)}%)")
                seen.add(d["label"])
        report["per_image"][p.name]["grounding_dino"] = {"latency_ms": lat, "count": len(dets), "top_unique": uniq[:8]}
        print(f"  {p.name:24s} -> {len(dets):2d} boxes | {lat:6.0f} ms | {', '.join(uniq[:6])}")
    report["summary_grounding_dino"] = {"load_s": gd_load}
    del gd_model, gd_proc

    # 4. Depth Anything V2 Small
    print("\n--- [4/4] depth-anything/Depth-Anything-V2-Small-hf ---")
    t0 = time.perf_counter()
    dp_id = "depth-anything/Depth-Anything-V2-Small-hf"
    dp_proc = AutoImageProcessor.from_pretrained(dp_id)
    dp_model = AutoModelForDepthEstimation.from_pretrained(dp_id).eval()
    dp_load = round(time.perf_counter() - t0, 2)
    for p in images:
        img = pil_cache[p.name]
        ti = time.perf_counter()
        inputs = dp_proc(images=img, return_tensors="pt")
        with torch.no_grad():
            d = dp_model(**inputs).predicted_depth.squeeze().cpu().numpy().astype(np.float32)
        lat = round((time.perf_counter() - ti) * 1000, 1)
        dn = (d - d.min()) / max(1e-6, float(d.max() - d.min()))
        stats = {"latency_ms": lat, "mean": round(float(dn.mean()), 3), "std": round(float(dn.std()), 3), "p90": round(float(np.percentile(dn, 90)), 3)}
        report["per_image"][p.name]["depth_v2"] = stats
        print(f"  {p.name:24s} -> mean={stats['mean']:.3f} std={stats['std']:.3f} p90={stats['p90']:.3f} | {lat} ms")
    report["summary_depth_v2"] = {"load_s": dp_load}

    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {OUT_JSON}")
    print("VN ViT-L-16 In-Taxonomy:", report["summary_vn_vit"])


if __name__ == "__main__":
    main()
