# Tech Stack & Conventions
- Mobile (`apps/mobile/`): Flutter + Dart (`>=3.4.0 <4.0.0`), Riverpod, GoRouter, Dio, Drift/SQLite, FL Chart, camera, image_picker, supabase_flutter, Be Vietnam Pro/Inter.
- Backend (`backend/`): Python 3.11 (`uv` venv at `backend/.venv`), FastAPI, Pydantic v2, pydantic-settings, httpx, pytest, ruff (line-length=100, rules E/F/I/UP/B).
- Database (`database/`): Supabase PostgreSQL (28 tables planned Phase 03), UUID PKs, `numeric` nutrition fields, `timestamptz`, RLS on private tables, meal nutrition snapshots.
- AI Research (`ai/`): PyTorch/OpenCV/ONNX Runtime, experiments E0-E14 (`ai/configs/experiments.yaml`), seeds 0/1/2, meal-level split anti-leakage.
- Secrets: NEVER commit `.env` or put `SUPABASE_SERVICE_ROLE_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `USDA_FDC_API_KEY` inside Flutter.
