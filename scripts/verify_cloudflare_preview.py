"""Verify CaloLens Cloudflare Worker v3 syntax, DOM integrity, routes, and Python parity."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "deploy" / "cloudflare" / "assets" / "index.html"
WORKER_PATH = ROOT / "deploy" / "cloudflare" / "worker.js"
SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"

sys.path.insert(0, str(ROOT / "backend"))
from app.schemas.nutrition import (
    FoodNutritionRecord,
    NutrientProfile,
    ServingConversion,
)
from app.services.nutrition_calculator import (
    calculate_food_macros,
    convert_serving_to_grams,
)


def _to_food_record(raw: dict) -> FoodNutritionRecord:
    return FoodNutritionRecord(
        food_id=raw["food_id"],
        name_vi=raw["name_vi"],
        name_en=raw.get("name_en"),
        aliases=raw.get("aliases", []),
        category=raw["category"],
        preparation_method=raw.get("preparation_method"),
        is_cooked=bool(raw.get("is_cooked", True)),
        is_composite_dish=bool(raw.get("is_composite_dish", False)),
        edible_portion_ratio=Decimal(str(raw["edible_portion_ratio"])),
        density_g_per_ml=(
            Decimal(str(raw["density_g_per_ml"]))
            if raw.get("density_g_per_ml") is not None
            else None
        ),
        nutrients_per_100g=NutrientProfile(
            calories_kcal=(
                Decimal(str(raw["calories_kcal"]))
                if raw.get("calories_kcal") is not None
                else None
            ),
            protein_g=(
                Decimal(str(raw["protein_g"])) if raw.get("protein_g") is not None else None
            ),
            carbs_g=Decimal(str(raw["carbs_g"])) if raw.get("carbs_g") is not None else None,
            fat_g=Decimal(str(raw["fat_g"])) if raw.get("fat_g") is not None else None,
            fiber_g=Decimal(str(raw["fiber_g"])) if raw.get("fiber_g") is not None else None,
            sugar_g=Decimal(str(raw["sugar_g"])) if raw.get("sugar_g") is not None else None,
            sodium_mg=(
                Decimal(str(raw["sodium_mg"])) if raw.get("sodium_mg") is not None else None
            ),
        ),
        data_source="calolens_vn_seed",
        source_record_id=f"seed-{raw['food_id']}",
        source_version=raw["source_version"],
        verification_status="pending_review",
        serving_units=[
            ServingConversion(
                unit=u["unit"],
                label_vi=u["label_vi"],
                grams_per_unit=Decimal(str(u["grams_per_unit"])),
                source="calolens_vn_seed",
            )
            for u in raw.get("serving_units", [])
        ],
    )


def check_js_syntax() -> None:
    html = HTML_PATH.read_text(encoding="utf-8")
    m = re.search(r"<script>([\s\S]*)</script>", html)
    assert m, "Missing inline <script> in assets/index.html"
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(m.group(1))
        tmp_js = Path(tf.name)
    try:
        r1 = subprocess.run(
            ["node", "--check", str(tmp_js)], check=False, capture_output=True, text=True
        )
        assert r1.returncode == 0, f"Inline HTML JS syntax error:\n{r1.stderr}"
        r2 = subprocess.run(
            ["node", "--check", str(WORKER_PATH)], check=False, capture_output=True, text=True
        )
        assert r2.returncode == 0, f"Worker JS syntax error:\n{r2.stderr}"
    finally:
        tmp_js.unlink(missing_ok=True)
    print("[PASS] node --check passed for BOTH assets/index.html <script> and worker.js")


def check_dom_ids() -> None:
    html = HTML_PATH.read_text(encoding="utf-8")
    html_ids = set(re.findall(r'id="([^"]+)"', html))
    js_match = re.search(r"<script>([\s\S]*)</script>", html)
    assert js_match
    js = js_match.group(1)
    # Include IDs created dynamically inside JS template strings
    used = set(re.findall(r'getElementById\("([^"]+)"\)', js))
    missing = sorted(used - html_ids)
    assert not missing, f"Missing DOM IDs referenced by JS: {missing}"
    print(f"[PASS] DOM ID parity verified ({len(used)} referenced IDs, 0 missing)")


def check_worker_routes_and_parity() -> None:
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    by_id = {f["food_id"]: _to_food_record(f) for f in seed["foods"]}

    test_cases = [
        {"food_id": "vn_sau_rieng", "quantity": 300, "unit": "g", "edible_basis": "whole"},
        {"food_id": "vn_mang_cut", "quantity": 250, "unit": "g", "edible_basis": "whole"},
        {"food_id": "vn_mit", "quantity": 200, "unit": "g", "edible_basis": "whole"},
        {"food_id": "vn_tra_sua", "quantity": 500, "unit": "ml", "edible_basis": "edible"},
        {"food_id": "vn_mi_quang", "quantity": 400, "unit": "g", "edible_basis": "edible"},
        {"food_id": "vn_com_tam_suon_trung", "quantity": 400, "unit": "g", "edible_basis": "edible"},
    ]

    node_script = f"""
import worker from "file://{WORKER_PATH.as_posix()}";
const calls = [
  ["GET", "/health"],
  ["GET", "/ready"],
  ["GET", "/manifest.webmanifest"],
  ["GET", "/icon.svg"],
  ["GET", "/sw.js"],
  ["GET", "/"],
  ["GET", "/samples/mi_quang.webp"],
  ["GET", "/samples/com_tam_suon_trung.webp"],
  ["GET", "/samples/pho_bo.webp"],
  ["GET", "/samples/com_ga_tra_sua.webp"],
  ["GET", "/samples/mi_quang.svg"],
  ["GET", "/api/v1/foods/categories"],
  ["GET", "/api/v1/sample-scans"],
  ["GET", "/api/v1/foods/search?q=b%C3%B2"],
  ["GET", "/api/v1/foods/search?q=b%C6%A1"],
];
const routeReport = [];
for (const [m, p] of calls) {{
  const res = await worker.fetch(new Request("https://preview.local" + p, {{ method: m }}));
  const buf = await res.arrayBuffer();
  routeReport.push({{ path: p, status: res.status, ct: res.headers.get("content-type"), bytes: buf.byteLength }});
}}
const calcRes = await worker.fetch(new Request("https://preview.local/api/v1/nutrition/calculate", {{
  method: "POST",
  headers: {{ "Content-Type": "application/json" }},
  body: JSON.stringify({{ items: {json.dumps(test_cases)} }})
}}));
const calcJson = await calcRes.json();
const boRes = await (await worker.fetch(new Request("https://preview.local/api/v1/foods/search?q=" + encodeURIComponent("bò")))).json();
const boFruitRes = await (await worker.fetch(new Request("https://preview.local/api/v1/foods/search?q=" + encodeURIComponent("bơ")))).json();
const clarifyRes = await (await worker.fetch(new Request("https://preview.local/api/v1/nutrition/clarify", {{
  method: "POST",
  headers: {{ "Content-Type": "application/json" }},
  body: JSON.stringify({{
    items: [{{ food_id: "vn_tra_sua", quantity: 520, unit: "g" }}, {{ food_id: "vn_pho_bo", quantity: 500, unit: "g" }}],
    answers: {{ milk_tea_sugar: "50%", broth_consumed: "Không" }}
  }})
}}))).json();
const sampleRes = await (await worker.fetch(new Request("https://preview.local/api/v1/sample-scans"))).json();
console.log(JSON.stringify({{
  routeReport, calcJson, boFirst: boRes.items[0]?.food_id, boFruitFirst: boFruitRes.items[0]?.food_id,
  clarifyRes, sampleCount: sampleRes.items.length, firstSampleImage: sampleRes.items[0].image
}}));
"""
    res = subprocess.run(
        ["node", "--input-type=module", "-e", node_script],
        check=False,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"Worker runtime error:\n{res.stderr}"
    out = json.loads(res.stdout)

    for r in out["routeReport"]:
        assert r["status"] == 200, f"Route failed: {r}"
        assert r["bytes"] > 0, f"Empty route body: {r}"
    assert out["boFirst"] == "vn_thit_bo_xao", f"Homograph bò failed: {out['boFirst']}"
    assert out["boFruitFirst"] == "vn_bo_trai", f"Homograph bơ failed: {out['boFruitFirst']}"
    assert out["sampleCount"] == 4 and out["firstSampleImage"].endswith(".webp")

    for i, tc in enumerate(test_cases):
        rec = by_id[tc["food_id"]]
        grams = convert_serving_to_grams(
            Decimal(str(tc["quantity"])),
            tc["unit"],
            density_g_per_ml=rec.density_g_per_ml,
        )
        if tc["edible_basis"] == "whole":
            grams *= rec.edible_portion_ratio
        py = calculate_food_macros(rec, grams)
        js = out["calcJson"]["items"][i]
        assert abs(float(py.edible_weight_g) - float(js["edible_weight_g"])) <= 0.01, (
            tc,
            py.edible_weight_g,
            js["edible_weight_g"],
        )
        assert abs(float(py.nutrients.calories_kcal) - float(js["nutrients"]["calories_kcal"])) <= 0.1, (
            tc,
            py.nutrients.calories_kcal,
            js["nutrients"]["calories_kcal"],
        )
        if py.nutrients.sodium_mg is None:
            assert js["nutrients"]["sodium_mg"] is None, f"null sodium coerced for {tc['food_id']}"

    assert out["clarifyRes"]["items"][0]["edible_weight_g"] == 442.0, out["clarifyRes"]["items"][0]
    assert out["clarifyRes"]["items"][1]["edible_weight_g"] == 440.0, out["clarifyRes"]["items"][1]

    print(f"[PASS] All {len(out['routeReport'])} Worker routes return HTTP 200 with non-empty bodies")
    print("[PASS] Vietnamese homograph search: bò -> vn_thit_bo_xao | bơ -> vn_bo_trai")
    print(f"[PASS] Math parity verified on {len(test_cases)} cases (incl. whole-fruit peel & null preservation)")
    print("[PASS] Clarification parity verified: trà sữa 50% -> 442g | phở bò không nước -> 440g")


if __name__ == "__main__":
    check_js_syntax()
    check_dom_ids()
    check_worker_routes_and_parity()
