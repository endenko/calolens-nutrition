# Current Status & Limitations (2026-12-30 — CaloLens v2.5.0)

## Live Production & GitHub
- **URL (Vercel, HTTPS):** `https://calolens-v6.vercel.app` (`version: 2.5.0`, `calolens-pwa-v25`, `170` foods / `16` categories, `10` real WebP photos + `10` Depth Anything V2 maps, `1,268,335 B` dist).
- **GitHub Source Repo (Public):** `https://github.com/endenko/calolens-nutrition` (`.github/workflows/` kept local unstaged due to missing `workflow` scope in `gh` token).
- **Android TWA APK/AAB (GitHub Releases):** `https://github.com/endenko/calolens-android-apk/releases/tag/v1.3.0` (loads live `v2.5.0` UI).

## v2.5.0 Upgrades
- Removed stray `data-qdelta` row accidentally inserted in `#tab-stats` (locked by regression test).
- Personal Saved Foods Library (`state.customFoods`, max 30) with checkbox `#mn-save-lib`, `#custom-foods-box` 1-tap re-log via Bottom Sheet.
- Diary live search filter (`#diary-search-inp`, diacritic-insensitive).
- Home 1-tap Favorites strip (`#home-fav-wrap`).
- Stats deterministic Water average + Peak/Lowest day cards (`#st-water-insights`).
- 170-Food search sort (`#search-sort`: default, `kcal_asc`, `kcal_desc`, `protein_desc`, `sugar_asc`).
- Non-medical descriptive Nutrition Tag Pills (`#sh-tags`: high protein/fiber/sodium/sugar, shown only when non-null).
- Added `backend/tests/test_v25_features.py` (4 tests) and updated `README.md`.

## Verified Checks (2026-12-30)
- `verify_cloudflare_preview.py`: `267/267` DOM IDs (`0` missing), `15/15` routes HTTP 200, `node --check` OK.
- `ruff check`: `All checks passed!`.
- `pytest backend/tests -q` (`PYTHONPATH=.`): `96 passed, 1 warning`.
