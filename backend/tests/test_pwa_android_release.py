"""Verify CaloLens v1.4 PWA, PNG icons, Privacy Policy, assetlinks.json, and Android APK/AAB."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "deploy" / "cloudflare" / "assets"
DIST_PUBLIC = ROOT / "deploy" / "vercel" / "dist" / "public"
ANDROID_DIR = ROOT / "deploy" / "android"


def test_png_icons_dimensions() -> None:
    expected = {
        "icon-192.png": (192, 192),
        "icon-512.png": (512, 512),
        "icon-512-maskable.png": (512, 512),
    }
    for name, size in expected.items():
        path = ASSETS / name
        assert path.exists(), f"Missing {path}"
        with Image.open(path) as img:
            assert img.size == size, f"{name} size {img.size} != {size}"


def test_twa_manifest_assetlinks_privacy_and_sw() -> None:
    mf_path = DIST_PUBLIC / "manifest.webmanifest"
    assert mf_path.exists(), "Run deploy/vercel/build_vercel.py first"
    mf = json.loads(mf_path.read_text(encoding="utf-8"))
    assert mf["id"] == "/"
    assert mf["scope"] == "/"
    assert len(mf["icons"]) >= 4
    assert len(mf["shortcuts"]) >= 3
    purposes = {i.get("purpose") for i in mf["icons"]}
    assert "maskable" in purposes

    al = json.loads((DIST_PUBLIC / ".well-known" / "assetlinks.json").read_text(encoding="utf-8"))
    assert al[0]["target"]["package_name"] == "com.calolens.app"
    fp = al[0]["target"]["sha256_cert_fingerprints"][0]
    assert re.fullmatch(r"([0-9A-F]{2}:){31}[0-9A-F]{2}", fp), f"Invalid SHA-256: {fp}"

    privacy = (DIST_PUBLIC / "privacy" / "index.html").read_text(encoding="utf-8")
    assert "localStorage" in privacy
    assert "Open Food Facts" in privacy
    assert "phi y tế" in privacy
    assert "Google Play Data Safety" in privacy

    sw = (DIST_PUBLIC / "sw.js").read_text(encoding="utf-8")
    assert "/privacy" in sw
    depth_entries = re.findall(r"/samples/[a-z0-9_]+_depth\.webp", sw)
    assert len(set(depth_entries)) == 10, f"Expected 10 depth maps in sw.js, got {depth_entries}"


def test_signed_android_apk_and_aab_structure() -> None:
    apk = ANDROID_DIR / "CaloLens-v1.3.apk"
    aab = ANDROID_DIR / "CaloLens-v1.3.aab"
    assert apk.exists() and aab.exists()
    with zipfile.ZipFile(apk) as z:
        names = z.namelist()
        assert "AndroidManifest.xml" in names
        assert any(n.endswith(".dex") for n in names)
        assert any(n.startswith("META-INF/") and n.endswith(".RSA") for n in names)
    with zipfile.ZipFile(aab) as z:
        assert "BundleConfig.pb" in z.namelist()
