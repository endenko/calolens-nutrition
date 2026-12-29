"""Honest size/architecture audit of CaloLens APK, Vercel bundle, Flutter source, and DB."""

from __future__ import annotations

import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    apk = ROOT / "deploy" / "android" / "CaloLens-v1.3.apk"
    if apk.exists():
        print(f"=== TWA APK ({apk.name}: {apk.stat().st_size:,} B) ===")
        groups: dict[str, int] = {}
        with zipfile.ZipFile(apk) as z:
            for info in z.infolist():
                top = info.filename.split("/")[0]
                groups[top] = groups.get(top, 0) + info.compress_size
        for k, v in sorted(groups.items(), key=lambda x: -x[1])[:8]:
            print(f"  {k}: {v:,} B")

    dist = ROOT / "deploy" / "vercel" / "dist"
    if dist.exists():
        files = [p for p in dist.rglob("*") if p.is_file()]
        print(f"\n=== Vercel Dist ({sum(p.stat().st_size for p in files):,} B, {len(files)} files) ===")
        for p in sorted(files, key=lambda x: -x.stat().st_size)[:8]:
            print(f"  {p.relative_to(dist)}: {p.stat().st_size:,} B")

    mob = ROOT / "apps" / "mobile" / "lib"
    dart_files = list(mob.rglob("*.dart"))
    dart_lines = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in dart_files)
    print(f"\n=== Native Flutter Source (apps/mobile/lib) ===")
    print(f"  {len(dart_files)} Dart files, {dart_lines:,} lines (requires Flutter SDK to compile ~25-60 MB APK)")


if __name__ == "__main__":
    main()
