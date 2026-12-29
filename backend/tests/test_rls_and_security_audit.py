"""Static RLS coverage, mobile secret-leak audit, and Flutter structural integrity checks."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_every_table_in_initial_schema_enables_rls() -> None:
    schema_sql = (ROOT / "database/migrations/0001_initial_schema.sql").read_text(encoding="utf-8")
    rls_sql = (ROOT / "database/policies/0002_rls_policies.sql").read_text(encoding="utf-8")

    created_tables = set(re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)\s*\(", schema_sql))
    rls_tables = set(re.findall(r"ALTER TABLE (\w+) ENABLE ROW LEVEL SECURITY;", rls_sql))
    assert len(created_tables) == 28, f"Expected 28 tables, found {len(created_tables)}"
    missing = created_tables - rls_tables
    assert not missing, f"Tables missing RLS: {sorted(missing)}"


def test_no_forbidden_secrets_and_flutter_structural_integrity() -> None:
    forbidden = (
        "SUPABASE_SERVICE_ROLE_KEY",
        "GEMINI_API_KEY",
        "OPENAI_API_KEY",
        "USDA_FDC_API_KEY",
    )
    mobile_lib = ROOT / "apps/mobile/lib"
    dart_files = sorted(mobile_lib.rglob("*.dart"))
    assert len(dart_files) >= 60, f"Expected full Flutter app, found {len(dart_files)} dart files"

    for f in dart_files:
        text = f.read_text(encoding="utf-8")
        code_lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("//")]
        joined = "\n".join(code_lines)

        for key in forbidden:
            assert key not in joined, f"Forbidden secret reference '{key}' found in {f}"

        assert not re.search(r"onPressed:\s*\(\)\s*\{\s*\}", text), (
            f"Empty onPressed callback found in {f}"
        )

        for m in re.finditer(r"import\s+'(\.\.[^']+)';", text):
            target = (f.parent / m.group(1)).resolve()
            assert target.exists(), f"Broken relative Dart import '{m.group(1)}' in {f}"

        # Balanced braces sanity check outside comments/strings (basic guard)
        assert text.count("{") == text.count("}"), f"Unbalanced braces in {f}"

    router_text = (mobile_lib / "core/config/app_router.dart").read_text(encoding="utf-8")
    routes = re.findall(r"GoRoute\(path:\s*'([^']+)'", router_text)
    assert len(routes) == 32, f"Expected 32 GoRouter routes, found {len(routes)}"
