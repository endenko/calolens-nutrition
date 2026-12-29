# Current Status & Limitations (2026-12-29 — CaloLens v2.3.0)

## Live Production & GitHub
- **URL (Vercel, HTTPS):** `https://calolens-v6.vercel.app` (`version: 2.3.0`, `calolens-pwa-v23`, `170` foods / `16` categories, `10` real WebP photos + `10` Depth Anything V2 maps, `1,253,844 B` dist).
- **GitHub Source Repo (Public):** `https://github.com/endenko/calolens-nutrition` (`.github/workflows/` kept local unstaged due to missing `workflow` scope in `gh` token).
- **Android TWA APK/AAB (GitHub Releases):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (loads live `v2.3.0` UI).

## v2.3.0 Deep Upgrades
- Camera preview Rotate `90°`, Center Square Crop `1:1`, Restore Original (`_applyQcTransform()`) feeding directly into Pixel QC and on-device ONNX `q4`.
- Official Vietnamese Circular 29/2023/TT-BYT OCR parser upgrade (`Chất bột đường`, `Đường tổng số`, `Chất xơ tổng số`, `Chất béo tổng số`) + **fixed real regex bug** where `đường` matched inside `bột đường` (negative lookbehind `(?<!bột\s)đường`) in both `backend/app/services/ocr_parser.py` and `deploy/vercel/build_vercel.py`.
- Dark mode contrast fix (`#B45309` / `#7C5200` -> `var(--warn-text)`).
- Keyboard `Escape` closes all modals/sheets; 45° angle photo clear button (`#angle-clear-btn`) + `reader.onerror`.
- Added `backend/tests/test_v23_integrity.py` (6 regression & integrity tests).

## Verified Checks (2026-12-29)
- `verify_cloudflare_preview.py`: `254/254` DOM IDs (`0` missing), `15/15` routes HTTP 200, `node --check` OK.
- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q` (`PYTHONPATH=.`): `89 passed, 1 warning`.
- Graphify (`graphify-out/`): `2,330` nodes, `4,786` edges, `157` communities, `0` missing/dangling/collapsed edges.
