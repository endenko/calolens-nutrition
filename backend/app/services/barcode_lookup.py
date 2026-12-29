"""Real Open Food Facts barcode lookup service (zero API key, strict null discipline).

Validates EAN-8 / UPC-A / EAN-13 digit format & GS1 checksum, queries the open
Open Food Facts v2 API, preserves missing nutrients as `None` (never coerces to 0),
and tags every result with `data_source="open_food_facts"`.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/api/v2/product/{code}.json"
OPEN_FOOD_FACTS_FIELDS = (
    "product_name,product_name_vi,brands,quantity,serving_size,serving_quantity,"
    "nutriments,image_front_small_url,nutriscore_grade"
)


def is_valid_gs1_barcode(code: str) -> bool:
    """Validate EAN-8, UPC-A (12), EAN-13, or GTIN-14 format and GS1 check digit."""
    c = code.strip()
    if not c.isdigit() or len(c) not in (8, 12, 13, 14):
        return False
    digits = [int(ch) for ch in c]
    check = digits[-1]
    body = digits[:-1]
    total = 0
    for idx, d in enumerate(reversed(body)):
        total += d * (3 if idx % 2 == 0 else 1)
    expected = (10 - (total % 10)) % 10
    return check == expected


def _opt_float(val: Any, scale: float = 1.0, decimals: int = 2) -> float | None:
    if val is None or val == "":
        return None
    try:
        num = float(val) * scale
    except (TypeError, ValueError):
        return None
    if num < 0:
        return None
    return round(num, decimals)


def parse_off_product(code: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    """Normalize an Open Food Facts API v2 response while preserving missing nutrients as None."""
    if payload.get("status") != 1:
        return None
    prod = payload.get("product")
    if not isinstance(prod, dict):
        return None
    nut = prod.get("nutriments") or {}
    name = (
        str(prod.get("product_name_vi") or "").strip()
        or str(prod.get("product_name") or "").strip()
        or f"Sản phẩm {code}"
    )
    sodium_mg = _opt_float(nut.get("sodium_100g"), scale=1000.0, decimals=1)
    if sodium_mg is None and nut.get("salt_100g") is not None:
        sodium_mg = _opt_float(nut.get("salt_100g"), scale=393.4, decimals=1)

    return {
        "barcode": code,
        "name": name,
        "brand": str(prod.get("brands") or "").strip() or None,
        "quantity": str(prod.get("quantity") or "").strip() or None,
        "serving_size": str(prod.get("serving_size") or "").strip() or None,
        "serving_quantity_g": _opt_float(prod.get("serving_quantity"), decimals=1),
        "nutriscore_grade": str(prod.get("nutriscore_grade") or "").strip().lower() or None,
        "image_url": str(prod.get("image_front_small_url") or "").strip() or None,
        "nutrients_per_100g": {
            "calories_kcal": _opt_float(nut.get("energy-kcal_100g"), decimals=1),
            "protein_g": _opt_float(nut.get("proteins_100g"), decimals=2),
            "carbs_g": _opt_float(nut.get("carbohydrates_100g"), decimals=2),
            "fat_g": _opt_float(nut.get("fat_100g"), decimals=2),
            "fiber_g": _opt_float(nut.get("fiber_100g"), decimals=2),
            "sugar_g": _opt_float(nut.get("sugars_100g"), decimals=2),
            "sodium_mg": sodium_mg,
        },
        "data_source": "open_food_facts",
        "source_record_id": f"off-{code}",
        "source_version": "openfoodfacts-api-v2",
        "is_estimate": False,
    }


def lookup_open_food_facts(code: str, *, timeout: float = 8.0) -> dict[str, Any] | None:
    """Query Open Food Facts v2 for a validated GS1 barcode."""
    cleaned = code.strip()
    if not is_valid_gs1_barcode(cleaned):
        raise ValueError(f"Invalid GS1 barcode checksum or length: '{cleaned}'")
    url = f"{OPEN_FOOD_FACTS_URL.format(code=cleaned)}?fields={OPEN_FOOD_FACTS_FIELDS}"
    req = urllib.request.Request(url, headers={"User-Agent": "CaloLens/0.8 (nutrition lookup)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(f"Open Food Facts HTTP {exc.code}") from exc
    return parse_off_product(cleaned, data)
