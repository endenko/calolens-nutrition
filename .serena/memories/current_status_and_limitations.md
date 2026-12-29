# Current Status & Limitations (2026-12-30 — CaloLens v2.4.0)

## Live Production & GitHub
- **URL (Vercel, HTTPS):** `https://calolens-v6.vercel.app` (`version: 2.4.0`, `calolens-pwa-v24`, `170` foods / `16` categories, `10` real WebP photos + `10` Depth Anything V2 maps, `1,260,340 B` dist).
- **GitHub Source Repo (Public):** `https://github.com/endenko/calolens-nutrition` (`.github/workflows/` kept local unstaged due to missing `workflow` scope in `gh` token).
- **Android TWA APK/AAB (GitHub Releases):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (loads live `v2.4.0` UI).

## v2.4.0 Upgrades
- Offline Barcode Cache (`state.barcodeCache`, max 30 real Open Food Facts records) with automatic offline fallback badge and `#bc-recent-wrap` quick chips + `Xóa cache`.
- Custom Water Bottle Input (`#water-custom-inp` / `#btn-water-custom`, 10–5000 ml).
- Live Atwater 4/4/9 Macro Share Bar (`#sh-macro-bar`, hidden when all macros are null) + quick delta buttons (`−50 / −10 / +10 / +50`) inside Bottom Sheet.
- Added `backend/tests/test_v24_features.py` (3 tests) and generalized `test_version_parity_current()`.

## Verified Checks (2026-12-30)
- `verify_cloudflare_preview.py`: `259/259` DOM IDs (`0` missing), `15/15` routes HTTP 200, `node --check` OK.
- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q` (`PYTHONPATH=.`): `92 passed, 1 warning`.
