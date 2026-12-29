"""Verify scoped Grounding DINO prompt profiles + `text_labels` vs noisy 26-class prompt.

Tests the 4 trickiest photos from the 10-photo benchmark:
- `banh_xeo.jpg` (previously false-positive `baguette sandwich 64%`)
- `banh_mi_caphe.jpg` (multi-item sandwich + coffee glass)
- `goi_cuon.jpg` (spring rolls + sauce)
- `trai_cay_nhiet_doi.jpg` (previously false-positive `baguette 59%` / `fried egg 54%`)

Uses `res["text_labels"]` (fixes transformers v4.51+ FutureWarning & `##th soup` truncation)
and threshold=0.38, text_threshold=0.30.
Writes `ai/evaluation/dino_scoped_comparison.json`.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

ROOT = Path(__file__).resolve().parents[2]
# Mirror of backend/app/services/hybrid_router.py DINO_PROMPT_PROFILES (keeps ai/ decoupled from FastAPI).
DINO_PROMPT_PROFILES: dict[str, str] = {
    "viet_meal": (
        "rice. noodles. grilled pork. boiled pork. chicken. beef. shrimp. "
        "fried egg. boiled egg. herbs. cucumber. sauce bowl. milk tea cup. coffee glass."
    ),
    "street_food": (
        "baguette sandwich. spring roll. crispy crepe. fried tofu. herbs. sauce bowl. coffee glass."
    ),
    "produce_fruits": "durian. mango. dragon fruit. watermelon. orange. banana. apple.",
}

DEMO_DIR = ROOT / "datasets" / "demo_samples"
OUT_JSON = ROOT / "ai" / "evaluation" / "dino_scoped_comparison.json"

TEST_CASES = [
    ("banh_xeo.jpg", "street_food"),
    ("banh_mi_caphe.jpg", "street_food"),
    ("goi_cuon.jpg", "street_food"),
    ("trai_cay_nhiet_doi.jpg", "produce_fruits"),
]


def main() -> None:
    model_id = "IDEA-Research/grounding-dino-tiny"
    proc = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForZeroShotObjectDetection.from_pretrained(model_id).eval()

    results = []
    for filename, profile_name in TEST_CASES:
        prompt = DINO_PROMPT_PROFILES[profile_name]
        img = Image.open(DEMO_DIR / filename).convert("RGB")
        t0 = time.perf_counter()
        inputs = proc(images=img, text=prompt, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
        res = proc.post_process_grounded_object_detection(
            outputs,
            inputs.input_ids,
            threshold=0.38,
            text_threshold=0.30,
            target_sizes=[img.size[::-1]],
        )[0]
        lat_ms = round((time.perf_counter() - t0) * 1000, 1)
        labels = res.get("text_labels") or res.get("labels") or []
        dets = sorted(
            [
                {
                    "label": str(lbl).strip(),
                    "score": round(float(sc), 4),
                    "box_norm": [
                        round(b[0] / img.width, 4),
                        round(b[1] / img.height, 4),
                        round(b[2] / img.width, 4),
                        round(b[3] / img.height, 4),
                    ],
                }
                for lbl, sc, b in zip(labels, res["scores"], res["boxes"].tolist(), strict=True)
            ],
            key=lambda d: -d["score"],
        )
        summary = [f"{d['label']}({int(d['score']*100)}%)" for d in dets[:6]]
        print(f"[{profile_name:14s}] {filename:24s} -> {len(dets):2d} boxes | {lat_ms:6.0f} ms | {', '.join(summary)}")
        results.append(
            {
                "image": filename,
                "profile": profile_name,
                "prompt": prompt,
                "threshold": 0.38,
                "latency_ms": lat_ms,
                "detections_count": len(dets),
                "detections": dets,
            }
        )

    payload = {"model_id": model_id, "uses_text_labels": True, "threshold": 0.38, "results": results}
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON}")


if __name__ == "__main__":
    main()
