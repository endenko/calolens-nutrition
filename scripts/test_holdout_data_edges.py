"""Fresh live edge-case verification for CaloLens v8 (barcode, image QC, clarify, nutrition math)."""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.request

BASE = "https://calolens-v6.vercel.app"


def req_json(method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"User-Agent": "CaloLens-HoldoutTest/1.0"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def main() -> None:
    passed = 0
    failed = []

    def check(cond: bool, label: str) -> None:
        nonlocal passed
        if cond:
            passed += 1
            print(f"[PASS] {label}")
        else:
            failed.append(label)
            print(f"[FAIL] {label}")

    print("=== 1. LIVE BARCODE EDGE CASES ===")
    for code, exp_status, tag in [
        ("8934563138165", 200, "Hảo Hảo"),
        ("8936017360221", 200, "CHIN-SU"),
        ("3017620422003", 200, "Nutella"),
        ("5449000000996", 200, "Coca-Cola"),
        ("8934588012228", 200, "Pepsi"),
        ("8934563106010", 404, "Valid EAN not found"),
        ("8934563138164", 400, "Bad checksum"),
        ("not-a-code", 400, "Non-numeric"),
    ]:
        st, data = req_json("GET", f"/api/v1/barcode/{code}")
        detail = f"name={data.get('name')} kcal={data.get('nutrients_per_100g',{}).get('calories_kcal')}" if st == 200 else data.get("error", {}).get("code")
        check(st == exp_status, f"barcode {tag} ({code}) -> HTTP {st} ({detail})")

    print("\n=== 2. LIVE IMAGE QC EDGE CASES ===")
    png_b64 = base64.b64encode(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR").decode()
    webp_b64 = base64.b64encode(b"RIFF\x24\x00\x00\x00WEBPVP8 ").decode()
    html_b64 = base64.b64encode(b"<html><body>hack").decode()

    for name, body, exp in [
        ("PNG valid", {"filename": "a.png", "mime_type": "image/png", "size_bytes": 50000, "width": 800, "height": 600, "mean_luminance": 120, "laplacian_var": 300, "overexposed_pct": 1, "underexposed_pct": 2, "header_b64": png_b64}, ("pass", "image/png")),
        ("WebP valid", {"filename": "b.webp", "mime_type": "image/webp", "size_bytes": 40000, "width": 720, "height": 540, "mean_luminance": 140, "laplacian_var": 250, "overexposed_pct": 0.5, "underexposed_pct": 1, "header_b64": webp_b64}, ("pass", "image/webp")),
        ("Overexposed", {"filename": "bright.png", "mime_type": "image/png", "size_bytes": 50000, "width": 800, "height": 600, "mean_luminance": 235, "laplacian_var": 300, "overexposed_pct": 28.5, "underexposed_pct": 0, "header_b64": png_b64}, ("usable_with_warnings", "image/png")),
        ("Underexposed", {"filename": "dark.png", "mime_type": "image/png", "size_bytes": 50000, "width": 800, "height": 600, "mean_luminance": 30, "laplacian_var": 220, "overexposed_pct": 0, "underexposed_pct": 42, "header_b64": png_b64}, ("usable_with_warnings", "image/png")),
        ("Blurry", {"filename": "blur.png", "mime_type": "image/png", "size_bytes": 50000, "width": 800, "height": 600, "mean_luminance": 130, "laplacian_var": 18, "overexposed_pct": 1, "underexposed_pct": 1, "header_b64": png_b64}, ("usable_with_warnings", "image/png")),
        ("Oversized 12MB", {"filename": "huge.png", "mime_type": "image/png", "size_bytes": 12 * 1024 * 1024, "width": 4000, "height": 3000, "header_b64": png_b64}, ("rejected", "image/png")),
        ("Spoofed HTML", {"filename": "evil.jpg", "mime_type": "image/jpeg", "size_bytes": 500, "width": 800, "height": 600, "header_b64": html_b64}, ("rejected", "unknown")),
    ]:
        st, d = req_json("POST", "/api/v1/images/qc", body)
        check(st == 200 and d.get("status") == exp[0] and d.get("verified_magic_format") == exp[1], f"QC {name} -> {d.get('status')} ({d.get('verified_magic_format')})")

    print("\n=== 3. LIVE CLARIFY & NUTRITION MATH EDGE CASES ===")
    st, d = req_json("POST", "/api/v1/nutrition/clarify", {"items": [{"food_id": "vn_goi_cuon", "quantity": 80}], "answers": {"item_count": "4 cuốn"}})
    check(st == 200 and d["items"][0]["edible_weight_g"] == 320 and d["totals"]["calories_kcal"] == 400, f"clarify Gỏi cuốn 4 cuốn -> {d['items'][0]['edible_weight_g']}g = {d['totals']['calories_kcal']} kcal")

    st, d = req_json("POST", "/api/v1/nutrition/clarify", {"items": [{"food_id": "vn_goi_cuon", "quantity": 80}], "answers": {"item_count": "Chưa rõ"}})
    check(st == 200 and d["items"][0]["edible_weight_g"] == 80, f"clarify Gỏi cuốn Chưa rõ -> stays {d['items'][0]['edible_weight_g']}g")

    st, d = req_json("POST", "/api/v1/nutrition/clarify", {"items": [{"food_id": "vn_sau_rieng", "quantity": 250}], "answers": {"edible_basis": "Cả vỏ/hạt"}})
    check(st == 200 and d["items"][0]["edible_weight_g"] == 80, f"clarify Sầu riêng cả vỏ 250g -> {d['items'][0]['edible_weight_g']}g")

    st, d = req_json("POST", "/api/v1/nutrition/calculate", {"items": [{"food_id": "vn_oc_luoc", "quantity": 250, "unit": "g", "edible_basis": "whole"}]})
    check(st == 200 and d["items"][0]["edible_weight_g"] == 100 and d["totals"]["calories_kcal"] == 92, f"Ốc luộc whole 250g -> {d['items'][0]['edible_weight_g']}g = {d['totals']['calories_kcal']} kcal")

    st, d = req_json("POST", "/api/v1/nutrition/calculate", {"items": [{"food_id": "vn_ca_phe_den_da", "quantity": 250, "unit": "ml"}]})
    check(st == 200 and d["items"][0]["edible_weight_g"] == 252.5, f"Cà phê đen đá 250ml -> {d['items'][0]['edible_weight_g']}g (d=1.01)")

    st, _ = req_json("POST", "/api/v1/nutrition/calculate", {"items": [{"food_id": "vn_not_real", "quantity": 100, "unit": "g"}]})
    check(st == 400, f"Unknown food_id -> HTTP {st}")

    st, _ = req_json("POST", "/api/v1/nutrition/calculate", {"items": []})
    check(st == 400, f"Empty items -> HTTP {st}")

    print(f"\nSUMMARY: {passed} PASSED, {len(failed)} FAILED")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
