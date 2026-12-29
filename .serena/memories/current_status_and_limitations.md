# Current Status & Limitations (2026-12-30 — CaloLens v2.6.0)

## Live Production & GitHub
- **URL (Vercel, HTTPS):** `https://calolens-v6.vercel.app` (`version: 2.6.0`, `calolens-pwa-v26`, `170` foods / `16` categories, `9` scan modes, `10` real WebP photos + `10` Depth Anything V2 maps, `1,276,696 B` dist).
- **GitHub Source Repo (Public):** `https://github.com/endenko/calolens-nutrition` (`.github/workflows/` kept local unstaged due to missing `workflow` scope in `gh` token).
- **Android TWA APK/AAB (GitHub Releases):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (loads live `v2.6.0` UI).

## v2.6.0 Upgrades
- Added 9th scan mode `⚖️ So sánh 2 món` (`#scan-pane-compare`, `/?tab=scan&mode=compare`) with 3 presets, `per100` vs `serving` toggle, null-safe `—` display, and 1-tap add buttons.
- Added `#btn-clear-day` in Diary with 5s Undo toast (`#btn-undo-day`).
- Made `inp-import` JSON restore merge-safe for `customFoods`, `favorites`, `barcodeCache`, and `aiScanHistory`.
- Updated stale `CaloLens v7` modal text inside `#btn-bell` to `CaloLens v2.6`.
- Added `backend/tests/test_v26_features.py` (4 tests) reaching **100 passing pytest tests**.

## Verified Checks (2026-12-30)
- `verify_cloudflare_preview.py`: `277/277` DOM IDs (`0` missing), `15/15` routes HTTP 200, `node --check` OK.
- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q` (`PYTHONPATH=.`): `100 passed, 1 warning`.
