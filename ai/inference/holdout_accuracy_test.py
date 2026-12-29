"""Unseen holdout accuracy & negative-control test for CaloLens AI models & Image QC.

Tests 6 completely NEW images never previously evaluated:
- 3 unseen in-taxonomy VN dishes: banh_cuon, bun_rieu, ca_kho_to
- 2 unseen OOD VN dishes/desserts: banh_mi_chao_cafe, che_ba_mau
- 1 REAL non-food negative control: app UI screenshot (does ViT-VN hallucinate food?)

Also computes real Pillow Pixel QC metrics and posts header magic bytes to live
`https://calolens-v6.vercel.app/api/v1/images/qc`.
"""

from __future__ import annotations

import base64
import json
import sys
import time
import urllib.request
from decimal import Decimal
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import (
    AutoImageProcessor,
    AutoModelForDepthEstimation,
    AutoModelForImageClassification,
)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.portion_estimator import estimate_by_serving_prior

HOLDOUT_DIR = ROOT / "datasets" / "holdout_samples"
SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
LABEL_MAP_PATH = ROOT / "backend" / "app" / "data" / "hf_viet_label_map.json"
OUT_JSON = ROOT / "ai" / "evaluation" / "holdout_6_images_report.json"
LIVE_QC_URL = "https://calolens-v6.vercel.app/api/v1/images/qc"

GROUND_TRUTH: dict[str, dict] = {
    "banh_cuon.jpg": {"group": "in_taxonomy", "expected_id": "vn_banh_cuon", "note": "Bánh cuốn nhân thịt"},
    "bun_rieu.jpg": {"group": "in_taxonomy", "expected_id": "vn_bun_rieu", "note": "Bún riêu cua"},
    "ca_kho_to.jpg": {"group": "in_taxonomy", "expected_id": "vn_ca_kho_to", "note": "Cá kho tộ (tối hơn)"},
    "banh_mi_chao_cafe.jpg": {"group": "ood_food", "expected_id": "vn_banh_mi_chao", "note": "OOD: Bánh mì chảo + cà phê đen"},
    "che_ba_mau.jpg": {"group": "ood_food", "expected_id": "vn_che_ba_mau", "note": "OOD: Chè ba màu (góc 45°)"},
    "non_food_ui.jpg": {"group": "non_food", "expected_id": None, "note": "Negative control: screenshot giao diện (không có đồ ăn)"},
}


def compute_pixel_qc(path: Path) -> dict:
    img = Image.open(path).convert("RGB")
    w, h = img.size
    thumb = img.copy()
    thumb.thumbnail((240, 240))
    arr = np.asarray(thumb, dtype=np.float32)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    mean_l = float(gray.mean())
    over_pct = float((gray > 245).mean() * 100)
    under_pct = float((gray < 15).mean() * 100)
    lap = (
        -4 * gray[1:-1, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
    )
    sharp_var = float(lap.var())
    header_b64 = base64.b64encode(path.read_bytes()[:16]).decode("ascii")
    payload = {
        "filename": path.name,
        "mime_type": "image/jpeg",
        "size_bytes": path.stat().st_size,
        "width": w,
        "height": h,
        "mean_luminance": round(mean_l, 1),
        "laplacian_var": round(sharp_var, 1),
        "overexposed_pct": round(over_pct, 2),
        "underexposed_pct": round(under_pct, 2),
        "header_b64": header_b64,
    }
    req = urllib.request.Request(
        LIVE_QC_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "CaloLens-Holdout/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        qc_resp = json.loads(resp.read().decode("utf-8"))
    return {
        "w": w, "h": h, "mean_l": round(mean_l, 1), "sharp_var": round(sharp_var, 1),
        "over_pct": round(over_pct, 2), "under_pct": round(under_pct, 2),
        "live_qc_status": qc_resp["status"], "magic": qc_resp["verified_magic_format"],
        "warnings": qc_resp["warnings"],
    }


def main() -> None:
    seed_foods = {f["food_id"]: f for f in json.loads(SEED_PATH.read_text(encoding="utf-8"))["foods"]}
    label_map = json.loads(LABEL_MAP_PATH.read_text(encoding="utf-8"))["labels"]

    images = sorted(p for p in HOLDOUT_DIR.glob("*.jpg") if p.name in GROUND_TRUTH)
    pil_cache = {p.name: Image.open(p).convert("RGB") for p in images}

    report: dict = {"images_count": len(images), "per_image": {}}
    print("=== [1/4] LIVE SERVER PIXEL QC ===")
    for p in images:
        qc = compute_pixel_qc(p)
        report["per_image"][p.name] = {"ground_truth": GROUND_TRUTH[p.name], "qc": qc}
        print(f"  {p.name:24s} -> {qc['live_qc_status']:20s} | L={qc['mean_l']:5.1f} sharp={qc['sharp_var']:6.1f} over={qc['over_pct']:4.1f}% under={qc['under_pct']:4.1f}% | {qc['warnings']}")

    print("\n=== [2/4] VietTung04/vit-l-16-food-classifier (HOLDOUT) ===")
    vn_id = "VietTung04/vit-l-16-food-classifier"
    vn_proc = AutoImageProcessor.from_pretrained(vn_id)
    vn_model = AutoModelForImageClassification.from_pretrained(vn_id).eval()
    in_ok = 0
    in_tot = 0
    for p in images:
        ti = time.perf_counter()
        inputs = vn_proc(images=pil_cache[p.name], return_tensors="pt")
        with torch.no_grad():
            probs = torch.softmax(vn_model(**inputs).logits[0], dim=-1)
        vals, idxs = torch.topk(probs, 3)
        lat = round((time.perf_counter() - ti) * 1000, 1)
        top3 = []
        for v, i in zip(vals.tolist(), idxs.tolist(), strict=True):
            raw = vn_model.config.id2label[i]
            mp = label_map.get(raw.lower().replace("_", " "), [raw, None])
            top3.append({"raw": raw, "name_vi": mp[0], "food_id": mp[1], "prob": round(v, 4)})
        gt = GROUND_TRUTH[p.name]
        ok = gt["group"] == "in_taxonomy" and top3[0]["food_id"] == gt["expected_id"]
        if gt["group"] == "in_taxonomy":
            in_tot += 1
            if ok:
                in_ok += 1
        fid = top3[0]["food_id"]
        det_kcal = None
        if fid and fid in seed_foods:
            pe = estimate_by_serving_prior(seed_foods[fid]["name_vi"])
            det_kcal = float(round(Decimal(str(seed_foods[fid]["calories_kcal"])) * pe.estimated_weight_g / Decimal(100), 1))
        blocked = top3[0]["prob"] < 0.55
        report["per_image"][p.name]["vn_vit"] = {"latency_ms": lat, "top1_ok": ok, "blocked_by_low_conf": blocked, "top3": top3, "det_kcal": det_kcal}
        tag = "OK" if ok else ("MISS" if gt["group"] == "in_taxonomy" else ("OOD-BLK" if blocked else "OOD-HI"))
        print(f"  [{tag:7s}] {p.name:24s} -> {top3[0]['name_vi']} ({top3[0]['prob']*100:5.1f}%) | kcal={det_kcal} | {lat} ms")
    del vn_model, vn_proc

    print("\n=== [3/4] nateraw/food (Food-101) ===")
    f1_id = "nateraw/food"
    f1_proc = AutoImageProcessor.from_pretrained(f1_id)
    f1_model = AutoModelForImageClassification.from_pretrained(f1_id).eval()
    for p in images:
        ti = time.perf_counter()
        inputs = f1_proc(images=pil_cache[p.name], return_tensors="pt")
        with torch.no_grad():
            probs = torch.softmax(f1_model(**inputs).logits[0], dim=-1)
        vals, idxs = torch.topk(probs, 3)
        lat = round((time.perf_counter() - ti) * 1000, 1)
        top3 = [{"label": f1_model.config.id2label[i], "prob": round(v, 4)} for v, i in zip(vals.tolist(), idxs.tolist(), strict=True)]
        report["per_image"][p.name]["food101"] = {"latency_ms": lat, "top3": top3}
        print(f"  {p.name:24s} -> {top3[0]['label']} ({top3[0]['prob']*100:5.1f}%) | {lat} ms")
    del f1_model, f1_proc

    print("\n=== [4/4] depth-anything/Depth-Anything-V2-Small-hf ===")
    dp_id = "depth-anything/Depth-Anything-V2-Small-hf"
    dp_proc = AutoImageProcessor.from_pretrained(dp_id)
    dp_model = AutoModelForDepthEstimation.from_pretrained(dp_id).eval()
    for p in images:
        ti = time.perf_counter()
        inputs = dp_proc(images=pil_cache[p.name], return_tensors="pt")
        with torch.no_grad():
            d = dp_model(**inputs).predicted_depth.squeeze().cpu().numpy().astype(np.float32)
        lat = round((time.perf_counter() - ti) * 1000, 1)
        dn = (d - d.min()) / max(1e-6, float(d.max() - d.min()))
        stats = {"latency_ms": lat, "mean": round(float(dn.mean()), 3), "std": round(float(dn.std()), 3), "p90": round(float(np.percentile(dn, 90)), 3)}
        report["per_image"][p.name]["depth_v2"] = stats
        print(f"  {p.name:24s} -> mean={stats['mean']:.3f} std={stats['std']:.3f} p90={stats['p90']:.3f} | {lat} ms")

    report["summary"] = {"in_taxonomy_top1": f"{in_ok}/{in_tot}"}
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved {OUT_JSON} | Holdout in-taxonomy Top-1: {in_ok}/{in_tot}")


if __name__ == "__main__":
    main()
