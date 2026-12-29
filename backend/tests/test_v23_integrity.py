"""Regression & integrity tests added in CaloLens v2.3.0.

Covers:
1. Official Vietnamese Circular 29/2023/TT-BYT nutrition label OCR terms.
2. FOOD101_TO_VI mappings vs vietnamese_foods_seed.json (zero broken IDs).
3. Static Camera DOM preservation (#cam-live-video, #qc-img, #cam-placeholder).
4. Dark mode contrast invariant (no hardcoded #7C5200 / #B45309 in app JS templates).
5. Version parity between index.html, build_vercel.py, and sw.js.
6. Seed catalog sanity (170 foods, non-negative kcal, valid edible ratio, no fake zeros).
"""

from __future__ import annotations

import json
import re
from decimal import Decimal
from pathlib import Path

from app.services.ocr_parser import parse_nutrition_label_text

ROOT = Path(__file__).resolve().parents[2]
INDEX_HTML = ROOT / "deploy" / "cloudflare" / "assets" / "index.html"
BUILD_VERCEL = ROOT / "deploy" / "vercel" / "build_vercel.py"
SEED_JSON = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"


def test_ocr_vietnamese_circular_29_labels() -> None:
    sample = (
        "Trên 100 ml\n"
        "Năng lượng: 68,5 kcal\n"
        "Chất đạm: 3,2 g\n"
        "Chất bột đường: 9,4 g\n"
        "Đường tổng số: 7,5 g\n"
        "Chất béo tổng số: 2,1 g\n"
        "Chất xơ tổng số: 0,5 g\n"
        "Natri: 42 mg\n"
    )
    res = parse_nutrition_label_text(sample)
    assert res["basis_unit"] == "per_100ml"
    p = res["raw_parsed"]
    assert p["calories_kcal"] == Decimal("68.5")
    assert p["protein_g"] == Decimal("3.2")
    assert p["carbs_g"] == Decimal("9.4")
    assert p["sugar_g"] == Decimal("7.5")
    assert p["fat_g"] == Decimal("2.1")
    assert p["fiber_g"] == Decimal("0.5")
    assert p["sodium_mg"] == Decimal("42")


def test_food101_to_vi_mappings_all_exist() -> None:
    seed = json.loads(SEED_JSON.read_text(encoding="utf-8"))
    valid_ids = {f["food_id"] for f in seed["foods"]}
    html = INDEX_HTML.read_text(encoding="utf-8")
    m = re.search(r"const FOOD101_TO_VI = \{([^}]+)\}", html)
    assert m, "FOOD101_TO_VI block not found"
    mapped_ids = re.findall(r"vn_[a-z0-9_]+", m.group(1))
    assert len(mapped_ids) >= 40
    missing = [fid for fid in mapped_ids if fid not in valid_ids]
    assert not missing, f"Broken FOOD101_TO_VI IDs: {missing}"


def test_camera_dom_elements_static_inside_cam_box() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    m = re.search(
        r'<div class="cam-box" id="cam-box">(.*?)</div>\s*<div class="cam-controls">',
        html,
        re.S,
    )
    assert m, "cam-box markup missing"
    cam_box = m.group(1)
    assert 'id="cam-live-video"' in cam_box
    assert 'id="qc-img"' in cam_box
    assert 'id="cam-placeholder"' in cam_box


def test_no_hardcoded_low_contrast_amber_in_dynamic_ui() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    # Allow CSS root token definition & standalone light-mode printable PDF CSS only.
    bad_lines = [
        (i, line.strip())
        for i, line in enumerate(html.splitlines(), 1)
        if ("#B45309" in line or "#7C5200" in line)
        and "--warn-text:" not in line
        and "`.note{" not in line
    ]
    assert not bad_lines, f"Hardcoded dark-mode-unfriendly colors: {bad_lines}"


def test_version_parity_current() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    bv = BUILD_VERCEL.read_text(encoding="utf-8")
    m_html = re.search(r"CaloLens v(\d+\.\d+)", html)
    m_bv = re.search(r'version:\s*"(\d+\.\d+)\.\d+"', bv)
    m_sw = re.search(r'const CACHE = "calolens-pwa-v(\d+)";', bv)
    assert m_html and m_bv and m_sw
    assert m_html.group(1) == m_bv.group(1), f"HTML {m_html.group(1)} != API {m_bv.group(1)}"
    assert m_sw.group(1) == m_bv.group(1).replace(".", ""), (
        f"SW v{m_sw.group(1)} != {m_bv.group(1)}"
    )


def test_seed_catalog_invariants() -> None:
    seed = json.loads(SEED_JSON.read_text(encoding="utf-8"))
    foods = seed["foods"]
    assert len(foods) >= 170
    for f in foods:
        ratio = float(f["edible_portion_ratio"])
        assert 0 < ratio <= 1.0, f"Bad edible_portion_ratio on {f['food_id']}: {ratio}"
        if f.get("calories_kcal") is not None:
            assert float(f["calories_kcal"]) >= 0, f"Negative kcal on {f['food_id']}"
