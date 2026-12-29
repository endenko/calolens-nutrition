"""Deep pre-APK static compiler & readiness audit for apps/mobile/ (Flutter)."""

from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
MOBILE = ROOT / "apps" / "mobile"


def main() -> None:
    pub = (MOBILE / "pubspec.yaml").read_text(encoding="utf-8")
    deps = set(re.findall(r"^  ([a-z0-9_]+):", pub, re.M))
    print("pubspec deps:", sorted(deps))

    darts = sorted((MOBILE / "lib").rglob("*.dart")) + sorted((MOBILE / "test").rglob("*.dart"))
    print(f"Total dart files (lib+test): {len(darts)}")

    pkg_issues = []
    rel_issues = []
    for f in darts:
        txt = f.read_text(encoding="utf-8")
        for m in re.finditer(r"import\s+'([^']+)'", txt):
            imp = m.group(1)
            if imp.startswith("package:"):
                pkg = imp.split(":")[1].split("/")[0]
                if pkg not in deps and pkg not in ("flutter", "flutter_test", "calolens"):
                    pkg_issues.append((str(f.relative_to(MOBILE)), imp))
            elif not imp.startswith("dart:"):
                tgt = (f.parent / imp).resolve()
                if not tgt.exists():
                    rel_issues.append((str(f.relative_to(MOBILE)), imp))

    print("Missing pubspec packages:", pkg_issues)
    print("Broken relative imports:", rel_issues)

    router_txt = (MOBILE / "lib/core/config/app_router.dart").read_text(encoding="utf-8")
    defined_routes = set(re.findall(r"path:\s*'([^']+)'", router_txt))
    missing_routes = []
    for f in darts:
        txt = f.read_text(encoding="utf-8")
        for m in re.finditer(r"context\.(?:go|push)\(\s*'([^']+)'", txt):
            r = m.group(1)
            if r.split("?")[0] not in defined_routes:
                missing_routes.append((r, str(f.relative_to(MOBILE))))
    print(f"Defined routes: {len(defined_routes)}")
    print("Missing routes:", missing_routes)

    gotchas = []
    for f in darts:
        txt = f.read_text(encoding="utf-8")
        rel = str(f.relative_to(MOBILE))
        # Flutter 3.24 -> 3.35 breaking/deprecated API checks
        if "CardTheme(" in txt:
            gotchas.append((rel, "CardTheme( -> Flutter 3.32+ requires CardThemeData("))
        if "DialogTheme(" in txt:
            gotchas.append((rel, "DialogTheme( -> Flutter 3.32+ requires DialogThemeData("))
        if "TabBarTheme(" in txt:
            gotchas.append((rel, "TabBarTheme( -> Flutter 3.32+ requires TabBarThemeData("))
        if "textScaleFactor" in txt:
            gotchas.append((rel, "textScaleFactor deprecated/removed"))
        if "primary:" in txt and "styleFrom(" in txt:
            gotchas.append((rel, "styleFrom(primary:) removed -> backgroundColor:"))
        if "onPrimary:" in txt and "styleFrom(" in txt:
            gotchas.append((rel, "styleFrom(onPrimary:) removed -> foregroundColor:"))
        if "MaterialStateProperty" in txt:
            gotchas.append((rel, "MaterialStateProperty -> WidgetStateProperty"))
        if "background:" in txt and "ColorScheme" in txt:
            gotchas.append((rel, "ColorScheme.background deprecated -> surface"))
        if "onBackground:" in txt and "ColorScheme" in txt:
            gotchas.append((rel, "ColorScheme.onBackground deprecated -> onSurface"))
        if re.search(r"\bprint\(", txt):
            gotchas.append((rel, "raw print("))
        if "withOpacity(" in txt:
            gotchas.append((rel, "withOpacity( deprecated in Flutter 3.27+ (info)"))
        if "TODO" in txt or "FIXME" in txt:
            gotchas.append((rel, "TODO/FIXME comment"))
        stripped = re.sub(r"//.*", "", txt)
        if stripped.count("{") != stripped.count("}"):
            gotchas.append((rel, f"BRACE mismatch {stripped.count('{')} vs {stripped.count('}')}"))
        if stripped.count("(") != stripped.count(")"):
            gotchas.append((rel, f"PAREN mismatch {stripped.count('(')} vs {stripped.count(')')}"))
        if stripped.count("[") != stripped.count("]"):
            gotchas.append((rel, f"BRACKET mismatch {stripped.count('[')} vs {stripped.count(']')}"))
        if "10.0.2.2" in txt or "localhost:8000" in txt or "127.0.0.1:8000" in txt:
            gotchas.append((rel, "Hardcoded emulator/localhost URL!"))
        if re.search(r"GEMINI_API_KEY|OPENAI_API_KEY|SUPABASE_SERVICE_ROLE_KEY|HF_TOKEN|USDA_FDC_API_KEY", txt):
            # Ignore doc comments mentioning never to put keys there
            code_lines = [ln for ln in txt.splitlines() if not ln.strip().startswith("//")]
            if any(re.search(r"GEMINI_API_KEY|OPENAI_API_KEY|SUPABASE_SERVICE_ROLE_KEY|HF_TOKEN|USDA_FDC_API_KEY", ln) for ln in code_lines):
                gotchas.append((rel, "POSSIBLE SECRET KEY IN MOBILE CODE!"))

        # Check for invalid `const` with non-const expressions like Theme.of / AppSpacing?
        # Check for `useMaterial3` or missing required widgets
        if "fl_chart" in txt:
            gotchas.append((rel, "Uses fl_chart -> check 0.69.x API compatibility"))

    print(f"\nAudit findings ({len(gotchas)}):")
    for g in gotchas:
        print(f"  - {g[0]}: {g[1]}")

    # Check assets referenced in pubspec
    for ad in ("assets/data", "assets/images", "assets/icons"):
        p = MOBILE / ad
        files = [x.name for x in p.iterdir() if x.name != ".gitkeep"] if p.exists() else []
        print(f"Asset dir {ad}: {len(files)} real file(s)")

    # Check intl / sdk / drift
    print("\nDrift files:", [str(f.relative_to(MOBILE)) for f in darts if "package:drift/" in f.read_text(encoding="utf-8")])
    print("build_runner in pubspec?:", "build_runner" in pub)
    print("android/ folder exists?:", (MOBILE / "android").exists())
    print("pubspec.yaml intl:", re.search(r"intl:.*", pub).group(0) if re.search(r"intl:.*", pub) else None)
    print("pubspec.yaml dart sdk:", re.search(r"sdk:.*", pub).group(0) if re.search(r"sdk:.*", pub) else None)


if __name__ == "__main__":
    main()
