"""Integrity tests for CaloLens v2.5.0 features.

Verifies personal custom foods library, diary search filter,
home favorites quick-add strip, stats water/peak/low insights,
search sort selector, nutrition tags, and zero stray qdelta in Stats.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX_HTML = ROOT / "deploy" / "cloudflare" / "assets" / "index.html"


def test_custom_foods_library_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "customFoods: []" in html
    assert 'id="mn-save-lib"' in html
    assert 'id="custom-foods-box"' in html
    assert "function renderCustomFoods(" in html


def test_diary_search_and_home_favorites_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="diary-search-inp"' in html
    assert 'id="home-fav-wrap"' in html
    assert "function renderHomeFavorites(" in html


def test_stats_water_insights_and_no_stray_qdelta() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="st-water-insights"' in html
    m = re.search(r'<section class="screen" id="tab-stats">(.*?)</section>', html, re.S)
    assert m, "tab-stats missing"
    assert "data-qdelta" not in m.group(1), "Stray qdelta buttons found in #tab-stats!"


def test_search_sort_and_nutrition_tags_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="search-sort"' in html
    for opt in ("kcal_asc", "kcal_desc", "protein_desc", "sugar_asc"):
        assert f'value="{opt}"' in html
    assert 'id="sh-tags"' in html
