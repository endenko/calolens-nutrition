"""Integrity tests for CaloLens v2.6.0 features.

Verifies side-by-side Food Comparator, clear-day undo button,
merge-safe JSON restore (customFoods/barcodeCache/favorites/aiScanHistory),
and updated notification bell text (no stale v7 label).
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX_HTML = ROOT / "deploy" / "cloudflare" / "assets" / "index.html"


def test_food_comparator_mode_and_controls_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'data-mode="compare"' in html
    assert 'id="scan-pane-compare"' in html
    assert 'id="cmp-a"' in html and 'id="cmp-b"' in html
    assert "function initCompareControls(" in html
    assert "function renderCompare(" in html


def test_clear_day_undo_button_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="btn-clear-day"' in html
    assert 'id="btn-undo-day"' in html


def test_json_import_merges_extended_user_collections() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "mergedCustom" in html
    assert "mergedFavs" in html
    assert "barcodeCache: {" in html


def test_bell_modal_not_stale_v7() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "CaloLens v7" not in html
    assert "CaloLens v2.6" in html
