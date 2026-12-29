"""External nutrition database clients (USDA FoodData Central & Open Food Facts).

Never fabricates nutrition records; missing fields stay None.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import httpx

USDA_BASE_URL = "https://api.nal.usda.gov/fdc/v1"
OFF_BASE_URL = "https://world.openfoodfacts.org/api/v2"

_USDA_NUTRIENT_MAP = {
    1008: "calories_kcal",
    1003: "protein_g",
    1005: "carbs_g",
    1004: "fat_g",
    1079: "fiber_g",
    2000: "sugar_g",
    1093: "sodium_mg",
}


def _opt_dec(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        dec = Decimal(str(value))
        return dec if dec >= 0 else None
    except Exception:
        return None


class USDAFoodDataClient:
    """Async client for USDA FoodData Central API."""

    def __init__(
        self,
        api_key: str | None,
        *,
        timeout: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.api_key = api_key
        self.timeout = timeout
        self.transport = transport

    async def search_foods(self, query: str, *, page_size: int = 10) -> list[dict[str, Any]]:
        if not self.api_key:
            return []
        params = {"query": query, "pageSize": page_size, "api_key": self.api_key}
        async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
            resp = await client.get(f"{USDA_BASE_URL}/foods/search", params=params)
            resp.raise_for_status()
            payload = resp.json()

        results: list[dict[str, Any]] = []
        for item in payload.get("foods", []):
            nutrients: dict[str, Decimal | None] = {
                "calories_kcal": None,
                "protein_g": None,
                "carbs_g": None,
                "fat_g": None,
                "fiber_g": None,
                "sugar_g": None,
                "sodium_mg": None,
            }
            for fn in item.get("foodNutrients", []):
                key = _USDA_NUTRIENT_MAP.get(fn.get("nutrientId"))
                if key:
                    nutrients[key] = _opt_dec(fn.get("value"))
            results.append(
                {
                    "food_id": f"usda_{item.get('fdcId')}",
                    "name_vi": item.get("description", ""),
                    "name_en": item.get("description", ""),
                    "nutrients_per_100g": nutrients,
                    "data_source": "usda_fdc",
                    "source_record_id": str(item.get("fdcId")),
                    "source_version": item.get("dataType") or "fdc",
                    "verification_status": "verified",
                }
            )
        return results


class OpenFoodFactsClient:
    """Async client for Open Food Facts packaged product lookups."""

    def __init__(
        self,
        user_agent: str = "CaloLens/0.1",
        *,
        timeout: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.user_agent = user_agent
        self.timeout = timeout
        self.transport = transport

    async def lookup_barcode(self, barcode: str) -> dict[str, Any] | None:
        url = f"{OFF_BASE_URL}/product/{barcode}.json"
        headers = {"User-Agent": self.user_agent}
        async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            payload = resp.json()

        if payload.get("status") != 1 or not payload.get("product"):
            return None
        prod = payload["product"]
        nutr = prod.get("nutriments", {})
        sodium_g = _opt_dec(nutr.get("sodium_100g"))
        sodium_mg = sodium_g * Decimal("1000") if sodium_g is not None else None
        return {
            "barcode": barcode,
            "product_name": prod.get("product_name") or prod.get("product_name_vi") or "",
            "manufacturer": prod.get("brands"),
            "serving_size_g": _opt_dec(prod.get("serving_quantity")),
            "net_weight_g": _opt_dec(prod.get("product_quantity")),
            "nutrients_per_100g": {
                "calories_kcal": _opt_dec(nutr.get("energy-kcal_100g")),
                "protein_g": _opt_dec(nutr.get("proteins_100g")),
                "carbs_g": _opt_dec(nutr.get("carbohydrates_100g")),
                "fat_g": _opt_dec(nutr.get("fat_100g")),
                "fiber_g": _opt_dec(nutr.get("fiber_100g")),
                "sugar_g": _opt_dec(nutr.get("sugars_100g")),
                "sodium_mg": sodium_mg,
            },
            "source": "open_food_facts",
            "verification_status": "pending_review",
        }
