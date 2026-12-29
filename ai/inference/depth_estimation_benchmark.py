"""Real Monocular Depth Estimation benchmark on Vietnamese meal demo photos.

Runs `depth-anything/Depth-Anything-V2-Small-hf` (Apache-2.0) on
`datasets/demo_samples/*.jpg`, saves lightweight colorized WebP depth maps
to `deploy/cloudflare/assets/samples/<stem>_depth.webp`, computes honest
relative-depth stats (cross-referenced with Grounding DINO detections when
available), and writes `ai/evaluation/depth_benchmark.json`.

IMPORTANT: Monocular relative depth does NOT provide metric centimeters or
grams without a calibrated reference object (e.g., known bowl diameter or
credit card) or multi-view geometry. All region stats are explicitly marked
as relative proxies.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation

ROOT = Path(__file__).resolve().parents[2]
DEMO_DIR = ROOT / "datasets" / "demo_samples"
OUT_WEBPS = ROOT / "deploy" / "cloudflare" / "assets" / "samples"
OUT_JSON = ROOT / "ai" / "evaluation" / "depth_benchmark.json"
MULTI_MODEL_JSON = ROOT / "ai" / "evaluation" / "multi_model_benchmark.json"

MODEL_ID = "depth-anything/Depth-Anything-V2-Small-hf"
MAX_VIS_WIDTH = 720

# Perceptually ordered dark-forest -> teal -> lime -> warm-gold -> coral ramp
# (matches CaloLens design tokens and remains readable in grayscale).
COLOR_STOPS = np.array(
    [
        [0.00, 12, 24, 34],    # far background (deep navy-forest)
        [0.25, 22, 74, 88],    # mid-far (deep teal)
        [0.50, 47, 140, 102],  # mid (primary green)
        [0.75, 198, 238, 100], # close / elevated (lime)
        [1.00, 255, 166, 77],  # closest peak (warm orange)
    ],
    dtype=np.float32,
)


def colorize_depth(depth_norm: np.ndarray) -> Image.Image:
    """Map a [0, 1] float32 depth array to an RGB PIL Image using COLOR_STOPS."""
    xp = COLOR_STOPS[:, 0]
    r = np.interp(depth_norm, xp, COLOR_STOPS[:, 1])
    g = np.interp(depth_norm, xp, COLOR_STOPS[:, 2])
    b = np.interp(depth_norm, xp, COLOR_STOPS[:, 3])
    rgb = np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def load_dino_boxes() -> dict[str, list[dict]]:
    if not MULTI_MODEL_JSON.exists():
        return {}
    data = json.loads(MULTI_MODEL_JSON.read_text(encoding="utf-8"))
    dino = data.get("models", {}).get("grounding_dino", {})
    out: dict[str, list[dict]] = {}
    for res in dino.get("results", []):
        img_name = res.get("image")
        if img_name:
            out[img_name] = res.get("detections", [])
    return out


def compute_region_proxies(
    depth_norm: np.ndarray, detections: list[dict]
) -> list[dict]:
    """Summarize relative depth inside each top unique Grounding DINO box."""
    h, w = depth_norm.shape
    bg_p15 = float(np.percentile(depth_norm, 15))
    seen: set[str] = set()
    proxies: list[dict] = []
    for det in sorted(detections, key=lambda d: float(d.get("score", 0.0)), reverse=True):
        label = str(det.get("label", "")).strip()
        if not label or label in seen:
            continue
        box = det.get("box_norm")
        if not isinstance(box, list) or len(box) != 4:
            continue
        x1 = max(0, min(w - 1, round(box[0] * w)))
        y1 = max(0, min(h - 1, round(box[1] * h)))
        x2 = max(x1 + 1, min(w, round(box[2] * w)))
        y2 = max(y1 + 1, min(h, round(box[3] * h)))
        patch = depth_norm[y1:y2, x1:x2]
        if patch.size == 0:
            continue
        mean_d = float(patch.mean())
        p90_d = float(np.percentile(patch, 90))
        proxies.append(
            {
                "label": label,
                "dino_score": round(float(det.get("score", 0.0)), 4),
                "mean_relative_depth": round(mean_d, 4),
                "p90_relative_depth": round(p90_d, 4),
                "elevation_vs_bg_p15": round(mean_d - bg_p15, 4),
                "area_fraction": round((x2 - x1) * (y2 - y1) / float(h * w), 4),
                "is_metric": False,
            }
        )
        seen.add(label)
        if len(proxies) >= 6:
            break
    return proxies


def main() -> None:
    OUT_WEBPS.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    t0 = time.perf_counter()
    processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForDepthEstimation.from_pretrained(MODEL_ID)
    model.to(device)
    model.eval()
    load_sec = round(time.perf_counter() - t0, 2)

    dino_map = load_dino_boxes()
    samples = sorted(DEMO_DIR.glob("*.jpg"))
    if not samples:
        raise FileNotFoundError(f"No demo JPG images found in {DEMO_DIR}")

    results: list[dict] = []
    for img_path in samples:
        img = Image.open(img_path).convert("RGB")
        orig_w, orig_h = img.size

        ti = time.perf_counter()
        inputs = processor(images=img, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = model(**inputs)
            predicted_depth = outputs.predicted_depth
        # Upsample to original image aspect ratio
        depth_tensor = torch.nn.functional.interpolate(
            predicted_depth.unsqueeze(1),
            size=(orig_h, orig_w),
            mode="bicubic",
            align_corners=False,
        ).squeeze()
        depth_np = depth_tensor.cpu().numpy().astype(np.float32)
        latency_ms = round((time.perf_counter() - ti) * 1000.0, 1)

        raw_min = float(depth_np.min())
        raw_max = float(depth_np.max())
        span = max(1e-6, raw_max - raw_min)
        depth_norm = (depth_np - raw_min) / span

        # Resize heatmap to lightweight WebP matching preview assets
        vis_img = colorize_depth(depth_norm)
        if orig_w > MAX_VIS_WIDTH:
            new_h = round(orig_h * (MAX_VIS_WIDTH / orig_w))
            vis_img = vis_img.resize((MAX_VIS_WIDTH, new_h), Image.Resampling.LANCZOS)
        out_webp = OUT_WEBPS / f"{img_path.stem}_depth.webp"
        vis_img.save(out_webp, format="WEBP", quality=80, method=6)

        # Compute summary & relative elevation proxies against Grounding DINO boxes
        dino_boxes = dino_map.get(img_path.name, [])
        region_proxies = compute_region_proxies(depth_norm, dino_boxes)

        results.append(
            {
                "image": img_path.name,
                "depth_map_asset": f"/samples/{out_webp.name}",
                "depth_map_bytes": out_webp.stat().st_size,
                "orig_size": [orig_w, orig_h],
                "vis_size": list(vis_img.size),
                "latency_ms": latency_ms,
                "raw_range": [round(raw_min, 3), round(raw_max, 3)],
                "norm_stats": {
                    "mean": round(float(depth_norm.mean()), 4),
                    "std": round(float(depth_norm.std()), 4),
                    "p10": round(float(np.percentile(depth_norm, 10)), 4),
                    "p50": round(float(np.percentile(depth_norm, 50)), 4),
                    "p90": round(float(np.percentile(depth_norm, 90)), 4),
                },
                "region_proxies": region_proxies,
                "metric_scale_calibrated": False,
                "caveat": (
                    "Relative inverse depth only (higher = closer/elevated vs table). "
                    "Not metric cm or grams without a calibrated reference object."
                ),
            }
        )
        print(
            f"[OK] {img_path.name} -> {out_webp.name} ({out_webp.stat().st_size} B) | "
            f"{latency_ms} ms | mean={depth_norm.mean():.3f} std={depth_norm.std():.3f} | "
            f"regions={len(region_proxies)}"
        )

    payload = {
        "model_id": MODEL_ID,
        "family": "Monocular Relative Depth Estimation (Depth Anything V2 Small)",
        "license": "apache-2.0",
        "device": device,
        "model_load_seconds": load_sec,
        "status": "ok",
        "metric_scale_calibrated": False,
        "results": results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {OUT_JSON} (load={load_sec}s, images={len(results)})")


if __name__ == "__main__":
    main()
