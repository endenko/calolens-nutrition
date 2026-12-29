"""Integrity tests for CaloLens v2.4.0 features.

Verifies offline barcode cache, custom water bottle input,
live Atwater macro distribution bar, and quick gram delta controls.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX_HTML = ROOT / "deploy" / "cloudflare" / "assets" / "index.html"


def test_offline_barcode_cache_and_recent_chips_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "barcodeCache: {}" in html
    assert "function _saveBarcodeCache(" in html
    assert "function renderRecentBarcodes(" in html
    assert 'id="bc-recent-wrap"' in html
    assert "Đang dùng cache ngoại tuyến" in html


def test_custom_water_input_and_handler_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="water-custom-inp"' in html
    assert 'id="btn-water-custom"' in html
    assert 'document.getElementById("btn-water-custom").onclick' in html


def test_sheet_macro_share_bar_and_quick_deltas_present() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="sh-macro-bar"' in html
    for d in ("-50", "-10", "10", "50"):
        assert f'data-qdelta="{d}"' in html
    assert "pK + cK + fK" in html
