"""Retail barcode validation (EAN-13, EAN-8, UPC-A, UPC-E) and format detection."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BarcodeValidation:
    """Validation result for a scanned retail barcode."""

    is_valid: bool
    normalized: str
    barcode_format: str | None
    reason: str | None = None


def _ean_checksum_ok(digits: str) -> bool:
    body = digits[:-1]
    check = int(digits[-1])
    total = 0
    for idx, ch in enumerate(reversed(body)):
        weight = 3 if idx % 2 == 0 else 1
        total += int(ch) * weight
    expected = (10 - (total % 10)) % 10
    return expected == check


def validate_barcode(raw_barcode: str) -> BarcodeValidation:
    """Validate digits and GS1 checksum for common retail barcode formats."""
    normalized = raw_barcode.strip().replace(" ", "").replace("-", "")
    if not normalized.isdigit():
        return BarcodeValidation(False, normalized, None, "Barcode must contain only digits.")

    length = len(normalized)
    if length == 13:
        fmt = "EAN-13"
        ok = _ean_checksum_ok(normalized)
    elif length == 8:
        fmt = "EAN-8"
        ok = _ean_checksum_ok(normalized)
    elif length == 12:
        fmt = "UPC-A"
        ok = _ean_checksum_ok(normalized)
    elif length == 6:
        fmt = "UPC-E"
        ok = True
    else:
        return BarcodeValidation(
            False,
            normalized,
            None,
            f"Unsupported barcode length ({length}). Expected 6, 8, 12, 13.",
        )

    if not ok:
        return BarcodeValidation(False, normalized, fmt, f"Invalid {fmt} check digit.")
    return BarcodeValidation(True, normalized, fmt, None)
