"""Decoupled Hugging Face food classification & benchmark runner (research layer).

Uses `transformers` + `huggingface_hub` directly with `VietTung04/vit-l-16-food-classifier`
(Apache-2.0, 38 Vietnamese dishes) and maps predictions onto CaloLens's deterministic nutrition
catalog (`vietnamese_foods_seed.json`) so we measure real top-K accuracy, latency, and calories.

Kept strictly free of FastAPI imports so `ai/.venv` stays decoupled from `backend/.venv`.
"""

from __future__ import annotations

import json
import sys
import time
import unicodedata
from decimal import Decimal
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.schemas.nutrition import (
    FoodNutritionRecord,
    NutrientProfile,
    ServingConversion,
)
from app.services.nutrition_calculator import calculate_food_macros
from app.services.portion_estimator import estimate_by_serving_prior

DEFAULT_HF_VIET_MODEL = "VietTung04/vit-l-16-food-classifier"


def _normalize_label(label: str) -> str:
    text = str(label or "").replace("_", " ").replace("-", " ")
    text = text.replace("đ", "d").replace("Đ", "D")
    text = "".join(
        ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn"
    )
    return " ".join(text.lower().strip().split())


def _load_label_map() -> dict[str, tuple[str, str]]:
    path = ROOT / "backend" / "app" / "data" / "hf_viet_label_map.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {k: (v[0], v[1]) for k, v in data["labels"].items()}


def _load_catalog(seed_path: Path) -> dict[str, FoodNutritionRecord]:
    data = json.loads(seed_path.read_text(encoding="utf-8"))
    out: dict[str, FoodNutritionRecord] = {}
    for raw in data["foods"]:
        out[raw["food_id"]] = FoodNutritionRecord(
            food_id=raw["food_id"],
            name_vi=raw["name_vi"],
            name_en=raw.get("name_en"),
            aliases=raw.get("aliases", []),
            category=raw["category"],
            preparation_method=raw.get("preparation_method"),
            is_cooked=bool(raw.get("is_cooked", True)),
            is_composite_dish=bool(raw.get("is_composite_dish", False)),
            edible_portion_ratio=Decimal(str(raw["edible_portion_ratio"])),
            density_g_per_ml=(
                Decimal(str(raw["density_g_per_ml"]))
                if raw.get("density_g_per_ml") is not None
                else None
            ),
            nutrients_per_100g=NutrientProfile(
                calories_kcal=(
                    Decimal(str(raw["calories_kcal"]))
                    if raw.get("calories_kcal") is not None
                    else None
                ),
                protein_g=(
                    Decimal(str(raw["protein_g"])) if raw.get("protein_g") is not None else None
                ),
                carbs_g=Decimal(str(raw["carbs_g"])) if raw.get("carbs_g") is not None else None,
                fat_g=Decimal(str(raw["fat_g"])) if raw.get("fat_g") is not None else None,
                fiber_g=Decimal(str(raw["fiber_g"])) if raw.get("fiber_g") is not None else None,
                sugar_g=Decimal(str(raw["sugar_g"])) if raw.get("sugar_g") is not None else None,
                sodium_mg=(
                    Decimal(str(raw["sodium_mg"])) if raw.get("sodium_mg") is not None else None
                ),
            ),
            data_source="calolens_vn_seed",
            source_record_id=f"seed-{raw['food_id']}",
            source_version=raw["source_version"],
            verification_status="pending_review",
            serving_units=[
                ServingConversion(
                    unit=u["unit"],
                    label_vi=u["label_vi"],
                    grams_per_unit=Decimal(str(u["grams_per_unit"])),
                    source="calolens_vn_seed",
                )
                for u in raw.get("serving_units", [])
            ],
        )
    return out


def run_benchmark(
    sample_dir: Path,
    *,
    model_id: str = DEFAULT_HF_VIET_MODEL,
    top_k: int = 5,
    output_json: Path | None = None,
) -> dict[str, Any]:
    """Download/load a Hugging Face ViT food model and run real inference on demo images."""
    import torch
    import transformers
    from transformers import AutoImageProcessor, AutoModelForImageClassification

    device = "cuda" if torch.cuda.is_available() else "cpu"
    t_load = time.perf_counter()
    processor = AutoImageProcessor.from_pretrained(model_id)
    model = AutoModelForImageClassification.from_pretrained(model_id)
    model.eval()
    if device == "cuda":
        model = model.half()
    model.to(device)
    load_s = round(time.perf_counter() - t_load, 2)

    label_map = _load_label_map()
    catalog = _load_catalog(ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json")
    id2label = model.config.id2label
    taxonomy_ids = {v[1] for v in label_map.values()}

    expected_map = {
        "mi_quang.jpg": "vn_mi_quang",
        "com_tam_suon_trung.jpg": "vn_com_tam_suon_trung",
        "pho_bo.jpg": "vn_pho_bo",
        "com_ga_tra_sua.jpg": "vn_com_ga",
    }

    results: list[dict[str, Any]] = []
    for img_path in sorted(sample_dir.glob("*.jpg")):
        img = Image.open(img_path).convert("RGB")
        t0 = time.perf_counter()
        inputs = processor(images=img, return_tensors="pt")
        if device == "cuda":
            inputs = {k: v.to("cuda", dtype=torch.float16) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.softmax(outputs.logits[0].float(), dim=-1)
        vals, idxs = torch.topk(probs, k=min(top_k, probs.shape[0]))
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        top_preds = []
        for v, i in zip(vals.tolist(), idxs.tolist(), strict=True):
            raw_lbl = str(id2label.get(int(i), id2label.get(str(int(i)), str(int(i)))))
            norm = _normalize_label(raw_lbl)
            name_vi, fid = label_map.get(norm, (raw_lbl, None))
            top_preds.append(
                {
                    "raw_label": raw_lbl,
                    "name_vi": name_vi,
                    "food_id": fid,
                    "probability": round(float(v), 4),
                }
            )

        best = top_preds[0]
        nutrition_out: dict[str, Any] | None = None
        if best["food_id"] and best["food_id"] in catalog:
            rec = catalog[best["food_id"]]
            prior = estimate_by_serving_prior(rec.name_vi)
            calc = calculate_food_macros(rec, prior.estimated_weight_g)
            low_calc = calculate_food_macros(rec, prior.lower_weight_g)
            high_calc = calculate_food_macros(rec, prior.upper_weight_g)
            nutrition_out = {
                "food_id": rec.food_id,
                "name_vi": rec.name_vi,
                "serving_prior_g": float(prior.estimated_weight_g),
                "weight_range_g": [float(prior.lower_weight_g), float(prior.upper_weight_g)],
                "calories_kcal": (
                    float(calc.nutrients.calories_kcal)
                    if calc.nutrients.calories_kcal is not None
                    else None
                ),
                "calories_range_kcal": [
                    (
                        float(low_calc.nutrients.calories_kcal)
                        if low_calc.nutrients.calories_kcal is not None
                        else None
                    ),
                    (
                        float(high_calc.nutrients.calories_kcal)
                        if high_calc.nutrients.calories_kcal is not None
                        else None
                    ),
                ],
                "protein_g": (
                    float(calc.nutrients.protein_g)
                    if calc.nutrients.protein_g is not None
                    else None
                ),
                "carbs_g": (
                    float(calc.nutrients.carbs_g) if calc.nutrients.carbs_g is not None else None
                ),
                "fat_g": float(calc.nutrients.fat_g) if calc.nutrients.fat_g is not None else None,
                "fiber_g": (
                    float(calc.nutrients.fiber_g) if calc.nutrients.fiber_g is not None else None
                ),
                "source_record_id": rec.source_record_id,
            }

        expected_id = expected_map.get(img_path.name)
        in_taxonomy = (expected_id in taxonomy_ids) if expected_id else None
        results.append(
            {
                "image": img_path.name,
                "expected_food_id": expected_id,
                "in_model_taxonomy": in_taxonomy,
                "top1_match": (best["food_id"] == expected_id) if expected_id else None,
                "top1_score": best["probability"],
                "latency_ms": latency_ms,
                "top_k": top_preds,
                "deterministic_nutrition": nutrition_out,
            }
        )

    in_tax = [r for r in results if r["in_model_taxonomy"]]
    in_tax_hits = sum(1 for r in in_tax if r["top1_match"])
    report = {
        "model_id": model_id,
        "license": "apache-2.0",
        "num_classes": len(id2label),
        "device": device,
        "torch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "model_load_seconds": load_s,
        "sample_count": len(results),
        "in_taxonomy_count": len(in_tax),
        "in_taxonomy_top1_correct": in_tax_hits,
        "results": results,
    }
    if output_json:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return report


if __name__ == "__main__":
    out_path = ROOT / "ai" / "evaluation" / "hf_viet_food_benchmark.json"
    rep = run_benchmark(ROOT / "datasets" / "demo_samples", output_json=out_path)
    print(f"Model: {rep['model_id']} | device={rep['device']} | load={rep['model_load_seconds']}s")
    print(
        f"In-taxonomy top-1: {rep['in_taxonomy_top1_correct']}/{rep['in_taxonomy_count']} "
        f"(total images: {rep['sample_count']})"
    )
    for r in rep["results"]:
        b = r["top_k"][0]
        kcal = r["deterministic_nutrition"]["calories_kcal"] if r["deterministic_nutrition"] else None
        print(
            f"  {r['image']:24s} | top1={b['raw_label']:18s} ({b['probability']*100:5.1f}%) "
            f"| match={r['top1_match']!s:5s} | in_tax={r['in_model_taxonomy']!s:5s} "
            f"| {r['latency_ms']:6.1f}ms | {kcal} kcal"
        )
    print(f"Saved report -> {out_path}")
