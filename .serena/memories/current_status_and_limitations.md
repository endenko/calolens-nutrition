# Current Status & Limitations (2026-12-29 — CaloLens v2.2.0)

## Live Production & GitHub
- **URL (Vercel, HTTPS):** `https://calolens-v6.vercel.app` (`version: 2.2.0`, `schema: 0.7.0`, `calolens-pwa-v22`, `170` foods / `16` categories, `10` real WebP photos + `10` Depth Anything V2 maps, `1,250,206 B` dist).
- **GitHub Source Repo (Public):** `https://github.com/endenko/calolens-nutrition` (`.github/workflows/` kept local unstaged due to missing `workflow` scope in `gh` token).
- **Android TWA APK/AAB (GitHub Releases):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (loads live `v2.2.0` UI).

## v2.2.0 Upgrades
- Fixed `#btn-run-real-ai` single-line label (`🤖 Nhận diện AI (ONNX q4)`) and `.screen-wrap` bottom padding (`122px + var(--safe-b)`) so bottom button clears the floating camera FAB.
- Added persisted local `aiScanHistory` (max 8 entries) with 1-tap `Mở` and `Xóa` on Camera tab.
- Added `#btn-share-today` (`📋 Chia sẻ hôm nay`) in Diary using `navigator.share` / clipboard fallback.
- Expanded `FOOD101_TO_VI` to `57` classes / `44` verified non-null seed IDs (`0` missing; honest `null` for unmatched Western/sweet dishes).
- Refreshed `README.md` with v2.2.0 live links, verified ONNX q4 benchmarks, and architecture invariants.

## Verified Checks (2026-12-29)
- `verify_cloudflare_preview.py`: `250/250` DOM IDs (`0` missing), `15/15` routes HTTP 200, `node --check` OK.
- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q` (`PYTHONPATH=.`): `83 passed, 1 warning in 15.14s`.
- Graphify (`graphify-out/`): `2,318` nodes, `4,764` edges, `146` communities, `0` missing/dangling/collapsed edges.

## Honest Known Limitations
- On-device Food-101 (`q4`, 57.6 MB) only covers 101 international classes; configure `GEMINI_API_KEY` on Vercel for Vietnamese multi-dish VLM (`gemini-3.5-flash-lite`).
- Native Flutter APK (~35 MB) cannot be built locally yet (no Flutter/Dart/Java/Android SDK, Docker stopped, `gh` token lacks `workflow` scope).
