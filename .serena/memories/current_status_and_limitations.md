# Current Status & Limitations (2026-12-29 — CaloLens v2.1.0)

## Live Production
- **URL (Vercel, HTTPS):** `https://calolens-v6.vercel.app` (`version: 2.1.0`, `schema: 0.7.0`, `170` foods / `16` categories, `10` real WebP photos + `10` Depth Anything V2 maps, `1,244,159 B` dist).
- **Android TWA APK/AAB (GitHub Releases):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (`CaloLens-v1.3.apk` `1,198,126 B` ~1.14 MB, SHA-256 `F1:6F:CE:7C:F0:2D:80:0D:62:1E:14:8B:ED:3D:4E:2F:1A:BC:20:B4:23:2B:24:B2:66:AA:B4:D3:17:43:3A:A9` verified via live `/.well-known/assetlinks.json`). TWA loads live `v2.1.0` web app automatically.

## v2.1.0 Root-Cause Phone Fixes (verified live)
1. **Camera DOM preservation:** Fixed `processImageFile()` and `resetCameraBox()` destroying `#cam-live-video` / `#cam-placeholder` (now toggled cleanly as siblings; `startLiveCamera()` hides `#qc-img`).
2. **On-device AI speed & reliability:** Switched `swin-finetuned-food101-ONNX` from `q8` (89 MB, timed out >89.5s) to `q4` (57.6 MB) — real live cold run `12.0-14.6s`, warm cached `2.1-3.0s` (`Phở bò -> pho 86.2%`, `Cơm tấm -> pork_chop 47.2%`, `Cơm gà -> grilled_salmon 36.0%` honest OOD limit). Added `crossOriginIsolated` single-thread WASM fallback, real MB progress bar (works without `content-length`), cancel button (`_aiRunToken`), and `top_k: 3` + `.slice(0, 3)`.
3. **FOOD101_TO_VI mapping integrity:** Fixed 8 nonexistent food IDs (`28/28` non-null IDs verified in `vietnamese_foods_seed.json`, `0` missing). Unmatched international items (`hot_dog`, `donuts`, `ice_cream`, `sushi`) stay `null` with honest `Tìm 170 món` button.
4. **Barcode camera cleanup:** Unified `stopBarcodeCamera()` stopping both `bcStream` and `zxingControls` + resetting `#bc-cam-btn` on `switchTab` and `setScanMode`.
5. **File load error handling:** Added `reader.onerror` and `imgEl.onerror` for unsupported HEIC/corrupted photos.
6. **Version & SW:** `calolens-pwa-v21` (network-first for `/`, `/privacy`, `/manifest.webmanifest`, `/api/`), `no-cache, no-store, must-revalidate` on `/` & `/sw.js`.

## Verified Checks (2026-12-29)
- `verify_cloudflare_preview.py`: `247/247` DOM IDs (`0` missing), `15/15` routes HTTP 200, `node --check` OK, math/homograph/clarification parity OK.
- `ruff check backend/app backend/tests ai/inference`: `All checks passed!`.
- `pytest backend/tests -q` (`PYTHONPATH=.`): `83 passed, 1 warning in 13.69s`.
- `verify_live_v21.mjs`: `0` JS errors, live `q4` inference verified, `live_ai_pho_bo.png` inspected.
- Graphify (`graphify-out/`): `2,308` nodes, `4,758` edges, `147` communities, `0` missing/dangling/collapsed edges, `2` self-loops.
- Flutter `apps/mobile/` static audit (`scripts/audit_flutter_pre_apk.py`): `65` Dart files, `0` broken imports/secrets/syntax mismatches.

## Honest Known Limitations
- On-device Food-101 (`q4`) only covers 101 international food classes; multi-dish Vietnamese meals (e.g., `cơm gà`, `bún đậu`, `mì Quảng`) need manual adjustment or configuring `GEMINI_API_KEY` on Vercel to enable `POST /api/v1/images/analyze` (`gemini-3.5-flash-lite`).
- Native Flutter APK (~35 MB) cannot be built locally yet (no Flutter/Dart/Java/Android SDK, Docker daemon stopped, `gh` token lacks `workflow` scope).
- `pwabuilder-cloudapk` `"signingMode": "mine"` returned HTTP 500; kept verified signed `v1.3.0` TWA APK/AAB (renders live `v2.1.0`).
- Local signing keystore remains strictly local (never commit/upload).
