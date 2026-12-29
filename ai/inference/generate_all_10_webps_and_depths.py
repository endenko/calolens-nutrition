"""Generate lightweight WebP photos + real Depth Anything V2 heatmaps for all 6 new test dishes.

Complements the existing 4 sample WebPs + depth maps so CaloLens v8 serves
10/10 real Vietnamese food photos AND 10/10 real monocular depth maps via Vercel Edge CDN.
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
OUT_DIR = ROOT / "deploy" / "cloudflare" / "assets" / "samples"
OUT_JSON = ROOT / "ai" / "evaluation" / "depth_10_photos.json"

MODEL_ID = "depth-anything/Depth-Anything-V2-Small-hf"
MAX_WIDTH = 720

COLOR_STOPS = np.array(
    [
        [0.00, 12, 24, 34],
        [0.25, 22, 74, 88],
        [0.50, 47, 140, 102],
        [0.75, 198, 238, 100],
        [1.00, 255, 166, 77],
    ],
    dtype=np.float32,
)

NEW_STEMS = [
    "banh_mi_caphe",
    "banh_xeo",
    "bun_bo_hue",
    "bun_dau_mam_tom",
    "goi_cuon",
    "trai_cay_nhiet_doi",
]
EXISTING_STEMS = [
    "com_ga_tra_sua",
    "com_tam_suon_trung",
    "mi_quang",
    "pho_bo",
]


def colorize_depth(depth_norm: np.ndarray) -> Image.Image:
    xp = COLOR_STOPS[:, 0]
    r = np.interp(depth_norm, xp, COLOR_STOPS[:, 1])
    g = np.interp(depth_norm, xp, COLOR_STOPS[:, 2])
    b = np.interp(depth_norm, xp, COLOR_STOPS[:, 3])
    return Image.fromarray(np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8), mode="RGB")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    proc = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForDepthEstimation.from_pretrained(MODEL_ID).eval()

    results = []
    for stem in NEW_STEMS:
        src = DEMO_DIR / f"{stem}.jpg"
        img = Image.open(src).convert("RGB")
        orig_w, orig_h = img.size

        # 1. Save crisp lightweight RGB WebP photo
        rgb_vis = img
        if orig_w > MAX_WIDTH:
            new_h = round(orig_h * (MAX_WIDTH / orig_w))
            rgb_vis = img.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
        rgb_out = OUT_DIR / f"{stem}.webp"
        rgb_vis.save(rgb_out, format="WEBP", quality=78, method=6)

        # 2. Run REAL Depth Anything V2 Small inference
        t0 = time.perf_counter()
        inputs = proc(images=img, return_tensors="pt")
        with torch.no_grad():
            pred = model(**inputs).predicted_depth
        depth_t = torch.nn.functional.interpolate(
            pred.unsqueeze(1), size=(orig_h, orig_w), mode="bicubic", align_corners=False
        ).squeeze()
        depth_np = depth_t.cpu().numpy().astype(np.float32)
        lat_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        dmin, dmax = float(depth_np.min()), float(depth_np.max())
        dn = (depth_np - dmin) / max(1e-6, dmax - dmin)
        dp_vis = colorize_depth(dn)
        if orig_w > MAX_WIDTH:
            dp_vis = dp_vis.resize((MAX_WIDTH, round(orig_h * (MAX_WIDTH / orig_w))), Image.Resampling.LANCZOS)
        dp_out = OUT_DIR / f"{stem}_depth.webp"
        dp_vis.save(dp_out, format="WEBP", quality=80, method=6)

        results.append(
            {
                "image": f"{stem}.jpg",
                "rgb_asset": f"/samples/{stem}.webp",
                "rgb_bytes": rgb_out.stat().st_size,
                "depth_map_asset": f"/samples/{stem}_depth.webp",
                "depth_map_bytes": dp_out.stat().st_size,
                "latency_ms": lat_ms,
                "raw_range": [round(dmin, 3), round(dmax, 3)],
                "norm_stats": {
                    "mean": round(float(dn.mean()), 4),
                    "std": round(float(dn.std()), 4),
                    "p10": round(float(np.percentile(dn, 10)), 4),
                    "p50": round(float(np.percentile(dn, 50)), 4),
                    "p90": round(float(np.percentile(dn, 90)), 4),
                },
                "metric_scale_calibrated": False,
                "caveat": (
                    "Relative inverse depth only (higher = closer/elevated vs table). "
                    "Not metric cm or grams without a calibrated reference object."
                ),
            }
        )
        print(f"[OK] {stem}: rgb={rgb_out.stat().st_size}B depth={dp_out.stat().st_size}B | {lat_ms} ms")

    # Merge with existing 4 results from depth_benchmark.json
    prev_path = ROOT / "ai" / "evaluation" / "depth_benchmark.json"
    merged = list(json.loads(prev_path.read_text(encoding="utf-8"))["results"]) if prev_path.exists() else []
    by_img = {r["image"]: r for r in merged}
    for r in results:
        by_img[r["image"]] = r
    OUT_JSON.write_text(
        json.dumps(
            {
                "model_id": MODEL_ID,
                "license": "apache-2.0",
                "metric_scale_calibrated": False,
                "total_images": len(by_img),
                "results": [by_img[k] for k in sorted(by_img)],
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Saved {OUT_JSON} ({len(by_img)} total photos & depth maps)")


if __name__ == "__main__":
    main()
