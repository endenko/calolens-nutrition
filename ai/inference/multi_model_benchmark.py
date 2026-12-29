"""Real multi-model Hugging Face benchmark across 3 distinct model families on CaloLens demo photos.

Models evaluated (all Apache-2.0, public, zero fake outputs):
1. `IDEA-Research/grounding-dino-tiny` (Zero-shot Multi-Object Bounding-Box Detector)
   -> Solves the multi-dish blind spot by detecting real normalized [x1, y1, x2, y2] boxes.
2. `nateraw/food` (ViT-Base Food-101 International Classifier)
   -> Tests cross-domain fallback behavior on Vietnamese meals vs Western taxonomy.
3. `CreatorJarvis/FoodExtract-Vision-SmolVLM2-500M-fine-tune` (Generative Multimodal VLM)
   -> Tests open-ended structured food/drink JSON extraction on meals incl. Cơm gà + Trà sữa.

Saves structured, honest measurements to `ai/evaluation/multi_model_benchmark.json`.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT / "datasets" / "demo_samples"
OUT_PATH = ROOT / "ai" / "evaluation" / "multi_model_benchmark.json"

GROUNDING_PROMPTS = [
    "rice",
    "noodles",
    "chicken",
    "pork",
    "beef",
    "shrimp",
    "fried egg",
    "boiled egg",
    "cucumber",
    "tomato",
    "herbs",
    "milk tea cup",
    "sauce bowl",
    "rice cracker",
    "peanuts",
    "broth soup",
]


def _extract_json_loose(text: str) -> dict[str, Any] | None:
    cleaned = text.strip()
    m = re.search(r"\{[\s\S]*\}", cleaned)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        return obj if isinstance(obj, dict) else None
    except (json.JSONDecodeError, ValueError):
        return None


def run_grounding_dino(images: list[Path]) -> dict[str, Any]:
    import torch
    from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

    model_id = "IDEA-Research/grounding-dino-tiny"
    t_load = time.perf_counter()
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForZeroShotObjectDetection.from_pretrained(model_id)
    model.eval()
    load_s = round(time.perf_counter() - t_load, 2)

    prompt = ". ".join(GROUNDING_PROMPTS) + "."
    per_image = []
    for p in images:
        img = Image.open(p).convert("RGB")
        w, h = img.size
        t0 = time.perf_counter()
        inputs = processor(images=img, text=prompt, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
        # transformers 5.x compatibility: try text_threshold or threshold kwargs cleanly
        try:
            res = processor.post_process_grounded_object_detection(
                outputs,
                inputs.input_ids,
                threshold=0.28,
                text_threshold=0.24,
                target_sizes=[(h, w)],
            )[0]
        except TypeError:
            res = processor.post_process_grounded_object_detection(
                outputs,
                inputs.input_ids,
                box_threshold=0.28,
                text_threshold=0.24,
                target_sizes=[(h, w)],
            )[0]
        ms = round((time.perf_counter() - t0) * 1000.0, 1)

        labels = res.get("text_labels") or res.get("labels") or []
        boxes_raw = res["boxes"].tolist()
        scores_raw = res["scores"].tolist()

        # Sort by score and cap at top 12 clean boxes
        dets = []
        for lbl, box, sc in sorted(
            zip(labels, boxes_raw, scores_raw, strict=False),
            key=lambda x: float(x[2]),
            reverse=True,
        )[:12]:
            x1, y1, x2, y2 = box
            dets.append(
                {
                    "label": str(lbl).strip(),
                    "score": round(float(sc), 4),
                    "box_norm": [
                        round(max(0.0, x1 / w), 4),
                        round(max(0.0, y1 / h), 4),
                        round(min(1.0, x2 / w), 4),
                        round(min(1.0, y2 / h), 4),
                    ],
                }
            )
        per_image.append(
            {
                "image": p.name,
                "image_size": [w, h],
                "latency_ms": ms,
                "detections_count": len(dets),
                "detections": dets,
            }
        )
        print(f"  [GroundingDINO] {p.name:24s} | boxes={len(dets):2d} | {ms:7.1f} ms | {[d['label'] for d in dets[:5]]}")

    return {
        "model_id": model_id,
        "family": "Zero-Shot Object Detection (Grounding DINO)",
        "license": "apache-2.0",
        "device": "cpu",
        "model_load_seconds": load_s,
        "status": "ok",
        "results": per_image,
    }


def run_food101_vit(images: list[Path]) -> dict[str, Any]:
    import torch
    from transformers import AutoImageProcessor, AutoModelForImageClassification

    model_id = "nateraw/food"
    t_load = time.perf_counter()
    processor = AutoImageProcessor.from_pretrained(model_id)
    model = AutoModelForImageClassification.from_pretrained(model_id)
    model.eval()
    load_s = round(time.perf_counter() - t_load, 2)
    id2label = model.config.id2label

    per_image = []
    for p in images:
        img = Image.open(p).convert("RGB")
        t0 = time.perf_counter()
        inputs = processor(images=img, return_tensors="pt")
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.softmax(outputs.logits[0].float(), dim=-1)
        vals, idxs = torch.topk(probs, k=3)
        ms = round((time.perf_counter() - t0) * 1000.0, 1)
        top_k = [
            {
                "label": str(id2label.get(int(i), str(int(i)))),
                "probability": round(float(v), 4),
            }
            for v, i in zip(vals.tolist(), idxs.tolist(), strict=True)
        ]
        per_image.append({"image": p.name, "latency_ms": ms, "top_k": top_k})
        print(f"  [Food-101 ViT ] {p.name:24s} | top1={top_k[0]['label']:20s} ({top_k[0]['probability']*100:5.1f}%) | {ms:6.1f} ms")

    return {
        "model_id": model_id,
        "family": "ViT-Base Food-101 Classifier (Western/Global)",
        "license": "apache-2.0",
        "num_classes": len(id2label),
        "device": "cpu",
        "model_load_seconds": load_s,
        "status": "ok",
        "results": per_image,
    }


def run_smolvlm2_food_extract(images: list[Path]) -> dict[str, Any]:
    import torch
    from transformers import AutoModelForImageTextToText, AutoProcessor

    model_id = "CreatorJarvis/FoodExtract-Vision-SmolVLM2-500M-fine-tune"
    t_load = time.perf_counter()
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForImageTextToText.from_pretrained(
        model_id,
        torch_dtype=torch.float32,
    )
    model.eval()
    load_s = round(time.perf_counter() - t_load, 2)

    per_image = []
    for p in images:
        # Downscale slightly for snappy CPU multimodal inference
        img = Image.open(p).convert("RGB")
        img.thumbnail((512, 512))
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": img},
                    {
                        "type": "text",
                        "text": (
                            "Extract all food and drink items visible in this image. "
                            'Return JSON: {"is_food": 1, "image_title": "...", "food_items": [...]}'
                        ),
                    },
                ],
            }
        ]
        t0 = time.perf_counter()
        inputs = processor.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        )
        in_len = inputs["input_ids"].shape[-1]
        with torch.no_grad():
            gen = model.generate(**inputs, max_new_tokens=160, do_sample=False)
        raw_text = processor.decode(gen[0][in_len:], skip_special_tokens=True).strip()
        ms = round((time.perf_counter() - t0) * 1000.0, 1)
        parsed = _extract_json_loose(raw_text)
        per_image.append(
            {
                "image": p.name,
                "latency_ms": ms,
                "raw_output": raw_text[:600],
                "parsed_json": parsed,
            }
        )
        print(f"  [SmolVLM2-500M] {p.name:24s} | {ms:7.1f} ms | parsed={parsed is not None} | {raw_text[:110]!r}")

    return {
        "model_id": model_id,
        "family": "Multimodal Vision-Language Model (SmolVLM2-500M SFT)",
        "license": "apache-2.0",
        "device": "cpu",
        "model_load_seconds": load_s,
        "status": "ok",
        "results": per_image,
    }


def main() -> None:
    images = sorted(SAMPLE_DIR.glob("*.jpg"))
    report: dict[str, Any] = {
        "sample_images": [p.name for p in images],
        "models": {},
    }

    for key, fn in [
        ("food101_vit", run_food101_vit),
        ("grounding_dino", run_grounding_dino),
        ("smolvlm2_vlm", run_smolvlm2_food_extract),
    ]:
        print(f"\n=== Running {key} ===")
        try:
            report["models"][key] = fn(images)
        except (ImportError, OSError, RuntimeError, ValueError, TypeError) as exc:
            print(f"  [ERROR] {key}: {type(exc).__name__}: {exc}")
            report["models"][key] = {
                "status": "error",
                "error": f"{type(exc).__name__}: {exc}",
            }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nSaved multi-model report -> {OUT_PATH}")


if __name__ == "__main__":
    main()
