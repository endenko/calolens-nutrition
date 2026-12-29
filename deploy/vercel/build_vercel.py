"""Build CaloLens v6 Vercel deployment bundle (single source of truth).

Outputs `deploy/vercel/dist/`:
- vercel.json (Edge CDN for real WebP photos/depth maps + Node 24 Serverless API)
- package.json
- public/index.html, icon.svg, manifest.webmanifest, sw.js
- public/samples/*.webp (4 real meal photos + 4 real Depth Anything V2 depth maps)
- public/samples/*.svg (fallback vector diagrams)
- api/index.js (zero-dependency Node 24 API handler with 100% Python<->JS parity)

Zero secrets, zero fabricated AI predictions.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED_PATH = ROOT / "backend" / "app" / "data" / "vietnamese_foods_seed.json"
ASSETS_DIR = ROOT / "deploy" / "cloudflare" / "assets"
HTML_PATH = ASSETS_DIR / "index.html"
SAMPLES_DIR = ASSETS_DIR / "samples"
DIST_DIR = ROOT / "deploy" / "vercel" / "dist"
PUBLIC_DIR = DIST_DIR / "public"
API_DIR = DIST_DIR / "api"

sys.path.insert(0, str(ROOT / "backend"))
from app.services.clarification_engine import (
    _BROTH_MULTIPLIERS_BY_DISH,
    _CONDENSED_MILK_MULTIPLIERS,
    _CONSUMED_MULTIPLIERS,
    _COOKING_OIL_MULTIPLIERS,
    _DEFAULT_BROTH_MULTIPLIERS,
    _HIGH_WASTE_FRUITS,
    _MILK_TEA_SUGAR_MULTIPLIERS,
    _PORTION_MULTIPLIERS,
    _UNCERTAIN_ANSWERS,
)

ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
    '<rect width="512" height="512" rx="116" fill="#174936"/>'
    '<path d="M126 196v-38a32 32 0 0 1 32-32h38M386 196v-38a32 32 0 0 0-32-32h-38'
    'M386 316v38a32 32 0 0 1-32 32h-38M126 316v38a32 32 0 0 0 32 32h38" '
    'fill="none" stroke="#C8F268" stroke-width="26" stroke-linecap="round"/>'
    '<path d="M256 154c-64 26-102 88-84 152 14 48 56 64 84 64s70-16 84-64'
    'c18-64-20-126-84-152Z" fill="#C8F268"/>'
    '<path d="M256 184v164" stroke="#174936" stroke-width="18" stroke-linecap="round"/>'
    '<path d="M256 264l42-34M256 296l-40-30" stroke="#174936" stroke-width="14" stroke-linecap="round"/>'
    "</svg>"
)

MANIFEST = {
    "id": "/",
    "name": "CaloLens — AI Nutrition & Food Scanner",
    "short_name": "CaloLens",
    "description": "Chụp món ăn, quét mã vạch, hiểu dinh dưỡng — 170 món Việt, 10 ảnh thật & Depth V2.",
    "lang": "vi",
    "start_url": "/",
    "scope": "/",
    "display": "standalone",
    "display_override": ["standalone", "minimal-ui"],
    "orientation": "portrait",
    "background_color": "#F4F7F2",
    "theme_color": "#174936",
    "categories": ["health", "food", "lifestyle"],
    "icons": [
        {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        {"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
    ],
    "shortcuts": [
        {"name": "Quét ảnh món ăn", "short_name": "Quét AI", "url": "/?tab=scan&mode=camera", "icons": [{"src": "/icon-192.png", "sizes": "192x192"}]},
        {"name": "Quét mã vạch", "short_name": "Mã vạch", "url": "/?tab=scan&mode=barcode", "icons": [{"src": "/icon-192.png", "sizes": "192x192"}]},
        {"name": "Xem Thống kê", "short_name": "Thống kê", "url": "/?tab=stats", "icons": [{"src": "/icon-192.png", "sizes": "192x192"}]},
        {"name": "Nhật ký bữa ăn", "short_name": "Nhật ký", "url": "/?tab=diary", "icons": [{"src": "/icon-192.png", "sizes": "192x192"}]},
    ],
}

ASSETLINKS = [
    {
        "relation": ["delegate_permission/common.handle_all_urls"],
        "target": {
            "namespace": "android_app",
            "package_name": "com.calolens.app",
            "sha256_cert_fingerprints": [
                "F1:6F:CE:7C:F0:2D:80:0D:62:1E:14:8B:ED:3D:4E:2F:1A:BC:20:B4:23:2B:24:B2:66:AA:B4:D3:17:43:3A:A9"
            ],
        },
    }
]

PRIVACY_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Chính sách quyền riêng tư — CaloLens</title>
<style>
  body { font-family: system-ui, -apple-system, sans-serif; background: #F4F7F2; color: #172920; margin: 0; padding: 24px 16px; line-height: 1.65; }
  .wrap { max-width: 720px; margin: 0 auto; background: #fff; border: 1px solid #E1EAE3; border-radius: 20px; padding: 24px; box-shadow: 0 8px 24px rgba(17,50,35,.06); }
  h1 { color: #174936; margin: 0 0 4px; font-size: 24px; }
  h2 { color: #174936; margin: 20px 0 6px; font-size: 17px; }
  .meta { font-size: 12.5px; color: #66776D; margin-bottom: 16px; }
  .box { background: #EAF7EF; border: 1px solid #BDEBD4; border-radius: 14px; padding: 12px 14px; font-size: 13.5px; margin: 14px 0; }
  a { color: #174936; font-weight: 700; }
  ul { padding-left: 20px; margin: 6px 0; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Chính sách quyền riêng tư — CaloLens</h1>
  <div class="meta">Cập nhật lần cuối: 2026-12-29 · Phiên bản ứng dụng: v2.3.0 · Package Android: <code>com.calolens.app</code></div>
  <div class="box"><strong>Tóm tắt nhanh:</strong> CaloLens ưu tiên lưu trữ ngoại tuyến (Offline-first). Toàn bộ nhật ký ăn uống, cân nặng, nước uống và tùy chọn cá nhân hiện được lưu <strong>cục bộ trên thiết bị của bạn</strong> (<code>localStorage</code>). Ứng dụng không bán dữ liệu, không gắn quảng cáo và không theo dõi hành vi bên thứ ba.</div>

  <h2>1. Dữ liệu chúng tôi xử lý</h2>
  <ul>
    <li><strong>Dữ liệu nhật ký (lưu cục bộ):</strong> tên hiển thị tùy chọn, mục tiêu dinh dưỡng, bữa ăn đã xác nhận, nước uống, cân nặng, combo yêu thích và ghi chú bữa ăn.</li>
    <li><strong>Ảnh &amp; Camera:</strong> chỉ truy cập ảnh bạn chủ động chụp hoặc chọn. Ứng dụng <strong>không</strong> tải lên toàn bộ thư viện ảnh. Kiểm tra chất lượng ảnh (QC) chạy trực tiếp trên thiết bị; chỉ gửi siêu dữ liệu pixel/magic bytes lên endpoint kiểm tra định dạng khi bạn thực hiện thao tác tải ảnh.</li>
    <li><strong>Mã vạch sản phẩm:</strong> khi bạn tra cứu mã vạch, mã số GS1 (EAN/UPC) được gửi ẩn danh tới API công cộng <em>Open Food Facts</em> để lấy bảng dinh dưỡng.</li>
    <li><strong>Giọng nói (tùy chọn):</strong> khi bạn nhấn nút mic 🎙️, trình duyệt/hệ điều hành xử lý nhận dạng giọng nói <code>vi-VN</code> qua Web Speech API.</li>
  </ul>

  <h2>2. Cam kết không huấn luyện trái phép &amp; không quảng cáo</h2>
  <p>CaloLens <strong>không</strong> sử dụng ảnh bữa ăn hay thông tin sức khỏe của bạn để huấn luyện mô hình AI khi chưa có sự đồng ý rõ ràng (explicit informed consent). Ứng dụng không chứa SDK quảng cáo hay tracking.</p>

  <h2>3. Cách xóa toàn bộ dữ liệu</h2>
  <p>Bạn có thể xóa toàn bộ nhật ký ngay trong ứng dụng tại <strong>Cá nhân → Xóa toàn bộ nhật ký cục bộ</strong>, hoặc xóa dữ liệu trình duyệt / gỡ cài đặt ứng dụng Android.</p>

  <h2>4. Tuyên bố phi y tế</h2>
  <p>Các ước tính calo, khẩu phần, chỉ số BMI, ngưỡng tham khảo WHO và câu trả lời từ Trợ lý dinh dưỡng chỉ mang tính <strong>theo dõi cá nhân phi y tế</strong>, không thay thế chẩn đoán hay tư vấn bác sĩ.</p>

  <h2>5. Summary (English — Google Play Data Safety)</h2>
  <p>CaloLens stores meal logs, weight entries, water intake, and preferences locally on the user's device (<code>localStorage</code>). Camera/gallery images are accessed strictly on user action and are not uploaded to cloud storage or used for AI training without consent. Barcode lookups query Open Food Facts anonymously using only the GS1 barcode string. No advertising, no third-party analytics, and no sale of personal data.</p>

  <p style="margin-top:20px"><a href="/">← Quay lại ứng dụng CaloLens</a></p>
</div>
</body>
</html>
"""

SW_JS = r"""const CACHE = "calolens-pwa-v23";
const SHELL = [
  "/", "/privacy", "/manifest.webmanifest", "/icon.svg",
  "/icon-192.png", "/icon-512.png", "/icon-512-maskable.png",
  "/api/v1/foods/categories", "/api/v1/foods?page=1&page_size=100",
  "/api/v1/foods?page=2&page_size=100", "/api/v1/sample-scans",
  "/api/v1/models/status", "/api/v1/ai/lab",
  "/samples/mi_quang.webp", "/samples/com_tam_suon_trung.webp",
  "/samples/pho_bo.webp", "/samples/com_ga_tra_sua.webp",
  "/samples/banh_mi_caphe.webp", "/samples/banh_xeo.webp",
  "/samples/bun_bo_hue.webp", "/samples/bun_dau_mam_tom.webp",
  "/samples/goi_cuon.webp", "/samples/trai_cay_nhiet_doi.webp",
  "/samples/mi_quang_depth.webp", "/samples/com_tam_suon_trung_depth.webp",
  "/samples/pho_bo_depth.webp", "/samples/com_ga_tra_sua_depth.webp",
  "/samples/banh_mi_caphe_depth.webp", "/samples/banh_xeo_depth.webp",
  "/samples/bun_bo_hue_depth.webp", "/samples/bun_dau_mam_tom_depth.webp",
  "/samples/goi_cuon_depth.webp", "/samples/trai_cay_nhiet_doi_depth.webp"
];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const u = new URL(e.request.url);
  if (u.origin !== location.origin) return;
  // Network-first for HTML pages, manifest, and API so phones NEVER get stuck on stale versions!
  const isDynamic =
    u.pathname === "/" ||
    u.pathname === "/index.html" ||
    u.pathname.startsWith("/privacy") ||
    u.pathname === "/manifest.webmanifest" ||
    u.pathname.startsWith("/api/");
  if (isDynamic) {
    e.respondWith(
      fetch(e.request, { cache: "no-store" })
        .then((r) => {
          if (r && r.ok) {
            const cp = r.clone();
            caches.open(CACHE).then((c) => c.put(e.request, cp)).catch(() => {});
          }
          return r;
        })
        .catch(() => caches.match(e.request))
    );
    return;
  }
  e.respondWith(
    caches.match(e.request).then((hit) => hit || fetch(e.request).then((r) => {
      if (r && r.ok) {
        const cp = r.clone();
        caches.open(CACHE).then((c) => c.put(e.request, cp)).catch(() => {});
      }
      return r;
    }))
  );
});
"""

VERCEL_JSON = {
    "version": 2,
    "rewrites": [
        {"source": "/health", "destination": "/api/index"},
        {"source": "/ready", "destination": "/api/index"},
        {"source": "/api/(.*)", "destination": "/api/index"},
        {"source": "/admin", "destination": "/index.html"},
        {"source": "/admin/", "destination": "/index.html"},
        {"source": "/privacy", "destination": "/privacy/index.html"},
        {"source": "/privacy/", "destination": "/privacy/index.html"},
    ],
    "headers": [
        {
            "source": "/samples/(.*)\\.webp",
            "headers": [
                {"key": "Content-Type", "value": "image/webp"},
                {"key": "Cache-Control", "value": "public, max-age=604800, immutable"},
                {"key": "X-Content-Type-Options", "value": "nosniff"},
            ],
        },
        {
            "source": "/",
            "headers": [
                {"key": "Cache-Control", "value": "no-cache, no-store, must-revalidate"},
            ],
        },
        {
            "source": "/sw\\.js",
            "headers": [
                {"key": "Cache-Control", "value": "no-cache, no-store, must-revalidate"},
            ],
        },
        {
            "source": "/\\.well-known/assetlinks\\.json",
            "headers": [
                {"key": "Content-Type", "value": "application/json; charset=utf-8"},
                {"key": "Cache-Control", "value": "public, max-age=300"},
            ],
        },
        {
            "source": "/(.*)",
            "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "X-Frame-Options", "value": "DENY"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
            ],
        },
    ],
}

API_TEMPLATE = r'''// CaloLens v6 — Vercel Serverless API (auto-generated by deploy/vercel/build_vercel.py)
// Single source of truth synced with backend/app/data/vietnamese_foods_seed.json & ai/evaluation/*.json
// ZERO secrets, ZERO fabricated AI predictions.

const SCHEMA_VERSION = __SCHEMA_VERSION__;
const CATEGORIES = __CATEGORIES__;
const RAW_FOODS = __RAW_FOODS__;
const AI_LAB_DATA = __AI_LAB_DATA__;
const HF_BENCHMARK_DATA = __HF_BENCHMARK_DATA__;
const WEBP_COUNT = __WEBP_COUNT__;
const DEPTH_COUNT = __DEPTH_COUNT__;

const PORTION_MULTIPLIERS = __PORTION_MULTIPLIERS__;
const CONSUMED_MULTIPLIERS = __CONSUMED_MULTIPLIERS__;
const DEFAULT_BROTH_MULT = __DEFAULT_BROTH_MULT__;
const BROTH_MULT_BY_DISH = __BROTH_MULT_BY_DISH__;
const MILK_TEA_SUGAR_MULT = __MILK_TEA_SUGAR_MULT__;
const CONDENSED_MILK_MULT = __CONDENSED_MILK_MULT__;
const COOKING_OIL_MULT = __COOKING_OIL_MULT__;
const HIGH_WASTE_FRUITS = __HIGH_WASTE_FRUITS__;
const UNCERTAIN = new Set(__UNCERTAIN__);

const FOODS = RAW_FOODS.map((r) => ({
  food_id: r[0],
  name_vi: r[1],
  name_en: r[2],
  aliases: r[3],
  category: r[4],
  preparation_method: r[5],
  is_cooked: r[6] === 1,
  is_composite_dish: r[7] === 1,
  edible_portion_ratio: r[8],
  density_g_per_ml: r[9],
  nutrients_per_100g: {
    calories_kcal: r[10],
    protein_g: r[11],
    carbs_g: r[12],
    fat_g: r[13],
    fiber_g: r[14],
    sugar_g: r[15],
    sodium_mg: r[16],
  },
  data_source: "calolens_vn_seed",
  source_record_id: "seed-" + r[0],
  source_version: r[17],
  verification_status: "pending_review",
  serving_units: r[18].map((u) => ({
    unit: u[0],
    label_vi: u[1],
    grams_per_unit: u[2],
    source: "calolens_vn_seed",
  })),
}));
const FOOD_BY_ID = new Map(FOODS.map((f) => [f.food_id, f]));

function normalizeVi(text) {
  if (!text) return "";
  return String(text)
    .replace(/đ/g, "d")
    .replace(/Đ/g, "D")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim()
    .replace(/\s+/g, " ");
}

function scoreFoodMatch(query, food) {
  const rawQ = String(query || "").toLowerCase().trim().replace(/\s+/g, " ");
  const q = normalizeVi(query);
  if (!q) return 1;
  const rawName = String(food.name_vi || "").toLowerCase().trim().replace(/\s+/g, " ");
  const rawAliases = (food.aliases || []).map((a) => String(a).toLowerCase().trim().replace(/\s+/g, " "));
  const nameVi = normalizeVi(rawName);
  const nameEn = normalizeVi(food.name_en || "");
  const aliases = rawAliases.map(normalizeVi);

  if (rawName === rawQ) return 120;
  if (rawAliases.some((a) => a === rawQ)) return 112;

  let bonus = 0;
  if (rawName.startsWith(rawQ)) bonus = 4;
  else if (rawName.includes(rawQ) || rawAliases.some((a) => a.includes(rawQ))) bonus = 2;

  if (nameVi === q) return 100 + bonus;
  if (aliases.some((a) => a === q)) return 90 + bonus;
  const wordStart = (needle, hay) => new RegExp(`(?:^|[\\s/()\\-])${needle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`).test(hay);
  if (nameVi.startsWith(q)) return 85 + bonus;
  if (wordStart(q, nameVi)) return 70 + bonus;
  if (aliases.some((a) => a.startsWith(q))) return 65 + bonus;
  if (aliases.some((a) => wordStart(q, a))) return 55 + bonus;
  if (nameEn === q) return 75;
  if (nameEn && wordStart(q, nameEn)) return 50;
  const tokens = q.split(" ");
  const haystack = [nameVi, nameEn, ...aliases].join(" ");
  if (tokens.length && tokens.every((t) => wordStart(t, haystack))) return 40 + bonus;
  if ((food.category === "fruits" || food.category === "drinks") && rawQ.split(" ").length >= 2) {
    for (const alias of rawAliases) {
      if (alias.length >= 4 && rawQ.startsWith(alias + " ")) return 52;
    }
  }
  return 0;
}

function searchFoods(query, limit = 20) {
  const scored = [];
  for (const f of FOODS) {
    const s = scoreFoodMatch(query, f);
    if (s > 0) scored.push([s, f.name_vi, f]);
  }
  scored.sort((a, b) => (b[0] !== a[0] ? b[0] - a[0] : a[1].localeCompare(b[1], "vi")));
  return scored.slice(0, limit).map((x) => x[2]);
}

function roundHalfUp(val, decimals) {
  if (val === null || val === undefined || Number.isNaN(val)) return null;
  const factor = 10 ** decimals;
  const shifted = val * factor;
  const rounded = shifted >= 0 ? Math.floor(shifted + 0.5 + 1e-12) : Math.ceil(shifted - 0.5 - 1e-12);
  return rounded / factor;
}

function scaleOpt(per100, grams, decimals) {
  if (per100 === null || per100 === undefined) return null;
  return roundHalfUp((grams / 100) * Number(per100), decimals);
}

function calculateItem(food, quantity, unit = "g", scalePct = 100, edibleBasis = "edible") {
  let grams = 0;
  if (unit === "g") grams = quantity;
  else if (unit === "kg") grams = quantity * 1000;
  else if (unit === "ml") {
    if (food.density_g_per_ml === null) throw new Error(`density_g_per_ml required for ${food.food_id}`);
    grams = quantity * Number(food.density_g_per_ml);
  } else {
    const su = (food.serving_units || []).find((x) => x.unit === unit);
    if (!su) throw new Error(`No conversion for unit '${unit}' on '${food.food_id}'`);
    grams = quantity * Number(su.grams_per_unit);
  }
  if (edibleBasis === "whole") grams *= Number(food.edible_portion_ratio || 1);
  const sg = (grams * scalePct) / 100;
  const p = food.nutrients_per_100g;
  return {
    food_id: food.food_id,
    name_vi: food.name_vi,
    edible_weight_g: roundHalfUp(sg, 2),
    nutrients: {
      calories_kcal: scaleOpt(p.calories_kcal, sg, 1),
      protein_g: scaleOpt(p.protein_g, sg, 2),
      carbs_g: scaleOpt(p.carbs_g, sg, 2),
      fat_g: scaleOpt(p.fat_g, sg, 2),
      fiber_g: scaleOpt(p.fiber_g, sg, 2),
      sugar_g: scaleOpt(p.sugar_g, sg, 2),
      sodium_mg: scaleOpt(p.sodium_mg, sg, 2),
    },
    source_record_id: food.source_record_id,
    source_version: food.source_version,
    is_estimate: true,
  };
}

function sumOpt(arr, d) {
  const ok = arr.filter((v) => v !== null && v !== undefined);
  return ok.length ? roundHalfUp(ok.reduce((a, b) => a + b, 0), d) : null;
}

function applyClarifyWeight(foodName, baseG, answers) {
  const nameL = String(foodName || "").toLowerCase();
  let g = Number(baseG);
  const pnum = (raw, suf) => {
    const m = String(raw || "").trim().toLowerCase().replace(",", ".").match(new RegExp(`^([0-9]+(?:\\.[0-9]+)?)\\s*(?:${suf})?$`));
    return m ? Number(m[1]) : null;
  };
  const rice = String(answers.rice_portion || "").trim().toLowerCase();
  if (nameL.includes("cơm") && !UNCERTAIN.has(rice)) {
    const cg = pnum(rice, "g");
    if (cg !== null) g = cg;
    else if (rice in PORTION_MULTIPLIERS) g *= PORTION_MULTIPLIERS[rice];
  }
  const rib = String(answers.rib_consumed || "").trim().toLowerCase();
  if (nameL.includes("sườn") && rib in CONSUMED_MULTIPLIERS) g *= CONSUMED_MULTIPLIERS[rib];
  const sauce = String(answers.fish_sauce_used || "").trim().toLowerCase();
  if (nameL.includes("nước mắm") && sauce in CONSUMED_MULTIPLIERS) g *= CONSUMED_MULTIPLIERS[sauce];
  const broth = String(answers.broth_consumed || "").trim().toLowerCase();
  if (broth in CONSUMED_MULTIPLIERS) {
    if (nameL.includes("nước dùng") || nameL.includes("nước lèo")) g *= CONSUMED_MULTIPLIERS[broth];
    else if (/mì quảng|mỳ quảng|phở|bún|hủ tiếu|bánh canh|mì vịt tiềm/.test(nameL) && !/sợi |bánh phở|bún tươi/.test(nameL)) {
      let mults = DEFAULT_BROTH_MULT;
      for (const [k, v] of Object.entries(BROTH_MULT_BY_DISH)) if (nameL.includes(k)) { mults = v; break; }
      if (broth in mults) g *= mults[broth];
    }
  }
  if (nameL.includes("trà sữa")) {
    const vol = String(answers.cup_volume_ml || "").trim().toLowerCase();
    if (!UNCERTAIN.has(vol)) { const ml = pnum(vol, "ml"); if (ml !== null) g = ml; }
    const sg = String(answers.milk_tea_sugar || "").trim().toLowerCase();
    if (sg in MILK_TEA_SUGAR_MULT) g *= MILK_TEA_SUGAR_MULT[sg];
  }
  const mk = String(answers.condensed_milk || "").trim().toLowerCase();
  if ((nameL.includes("cà phê sữa") || nameL.includes("cafe sữa")) && mk in CONDENSED_MILK_MULT) g *= CONDENSED_MILK_MULT[mk];
  const oil = String(answers.cooking_oil || "").trim().toLowerCase();
  if ((nameL.includes("chiên") || nameL.includes("xào")) && oil in COOKING_OIL_MULT) g *= COOKING_OIL_MULT[oil];
  const ed = String(answers.edible_basis || "").trim().toLowerCase();
  if (ed === "cả vỏ/hạt" || ed === "whole") {
    for (const [k, r] of Object.entries(HIGH_WASTE_FRUITS)) if (nameL.includes(k)) { g *= r; break; }
  }
  const sw = String(answers.sweetness_level || "").trim().toLowerCase();
  if (/sinh tố|nước mía|chè/.test(nameL) && sw in MILK_TEA_SUGAR_MULT) g *= MILK_TEA_SUGAR_MULT[sw];
  const cntRaw = String(answers.item_count || "").trim().toLowerCase();
  if (!UNCERTAIN.has(cntRaw)) {
    const cnt = pnum(cntRaw, "cuốn|cái|chén|miếng|viên");
    if (cnt !== null && cnt > 0) {
      const pieceMap = { "gỏi cuốn": 80, "chả giò": 45, "nem rán": 45, "nem nướng": 80, "nem chua": 30, "bánh khọt": 36, "bánh căn": 38, "bánh bột lọc": 28, "bánh bèo": 36, "bò lá lốt": 25, "bò bía": 65 };
      for (const [k, ug] of Object.entries(pieceMap)) if (nameL.includes(k)) { g = cnt * ug; break; }
    }
  }
  return roundHalfUp(Math.max(0, g), 1);
}

function buildCategories() {
  const c = {};
  for (const f of FOODS) c[f.category] = (c[f.category] || 0) + 1;
  return CATEGORIES.map((x) => ({ ...x, item_count: c[x.slug] || 0 }));
}

const SAMPLE_SPECS = [
  {
    id: "mi_quang", short_title: "Mì Quảng", title: "Mì Quảng tôm thịt",
    image: "/samples/mi_quang.webp", depth_image: "/samples/mi_quang_depth.webp",
    aspect: "1 / 1", is_vector_map: false,
    composite_id: "vn_mi_quang", composite_g: 400,
    note: "Đậu phộng rang (15 g) + bánh tráng nướng (20 g) tạo ~154 kcal dễ bị tính thiếu trong bản ghi gộp.",
    questions: [{ field: "broth_consumed", question: "Bạn có ăn hết phần nước dùng không?", options: ["Không", "Một phần", "Gần hết", "Toàn bộ"] }],
    components: [
      ["vn_soi_mi_quang", 180, [45, 73], "Sợi mì", [49, 54, 28, 27]],
      ["vn_thit_heo_luoc", 60, [24, 60], "Thịt heo", [33, 61, 10, 14]],
      ["vn_tom_luoc", 30, [56, 43], "Tôm", [53, 45, 10, 9]],
      ["vn_trung_luoc", 10, [45, 51], "Trứng", [45, 51, 5, 6]],
      ["vn_dau_phong_rang", 15, [62, 64], "Đậu phộng", [52, 60, 9, 8]],
      ["vn_banh_trang_nuong", 20, [29, 31], "Bánh tráng", [29, 32, 16, 13]],
      ["vn_nuoc_dung_mi_quang", 90, null, "Nước dùng", [45, 54, 27, 26]],
      ["vn_rau_song", 40, [76, 22], "Rau sống", [76, 22, 20, 16]],
    ],
  },
  {
    id: "com_tam", short_title: "Cơm tấm", title: "Cơm tấm sườn trứng",
    image: "/samples/com_tam_suon_trung.webp", depth_image: "/samples/com_tam_suon_trung_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_com_tam_suon_trung", composite_g: 400,
    note: "Khớp gần tuyệt đối (~0%), nhưng mỡ hành (10 g = 70 kcal) + nước mắm pha (20 g = 28 kcal) là 98 kcal ẩn.",
    questions: [
      { field: "rice_portion", question: "Phần cơm của bạn là ít, bình thường hay nhiều?", options: ["Ít cơm", "Bình thường", "Nhiều cơm"] },
      { field: "rib_consumed", question: "Bạn có ăn hết phần sườn không?", options: ["Một phần", "Gần hết", "Toàn bộ"] },
      { field: "fish_sauce_used", question: "Bạn có dùng hết nước mắm không?", options: ["Không", "Một phần", "Gần hết", "Toàn bộ"] },
    ],
    components: [
      ["vn_com_trang", 180, [30, 50], "Cơm", [36, 39, 13, 16]],
      ["vn_suon_nuong", 120, [51, 70], "Sườn", [51, 70, 14, 20]],
      ["vn_trung_chien", 50, [26, 75], "Trứng", [27, 73, 10, 16]],
      ["vn_dua_leo", 30, [57, 25], "Dưa leo", [55, 28, 9, 9]],
      ["vn_ca_chua", 30, [63, 41], "Cà chua", [60, 39, 8, 10]],
      ["vn_mo_hanh", 10, [27, 30], "Mỡ hành", [35, 35, 9, 8]],
      ["vn_nuoc_mam_pha", 20, [73, 15], "Nước mắm", [73, 15, 9, 14]],
    ],
  },
  {
    id: "pho_bo", short_title: "Phở bò", title: "Phở bò tái chín",
    image: "/samples/pho_bo.webp", depth_image: "/samples/pho_bo_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_pho_bo", composite_g: 500,
    note: "Chênh nhẹ do thành phần dùng thịt bò nạc + nước dùng trong (20 kcal/100g) ít béo hơn giả định tô gộp.",
    questions: [{ field: "broth_consumed", question: "Bạn có ăn hết phần nước dùng không?", options: ["Không", "Một phần", "Gần hết", "Toàn bộ"] }],
    components: [
      ["vn_banh_pho", 180, [52, 68], "Bánh phở", [50, 58, 18, 20]],
      ["vn_thit_bo_xao", 80, [41, 56], "Thịt bò", [50, 52, 18, 22]],
      ["vn_nuoc_dung_pho", 250, [62, 34], "Nước dùng", [49, 51, 22, 29]],
      ["vn_rau_song", 40, [16, 23], "Giá & rau", [16, 24, 11, 16]],
    ],
  },
  {
    id: "com_ga_tra_sua", short_title: "Cơm gà + Trà sữa", title: "Cơm gà + Trà sữa (chống rơi đồ uống)",
    image: "/samples/com_ga_tra_sua.webp", depth_image: "/samples/com_ga_tra_sua_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_com_ga", composite_g: 380,
    note: "Nếu nhận nhầm cơm vàng nấu nước gà thành cơm trắng thường, calo tụt thêm 63 kcal! Đồ uống Trà sữa luôn được giữ độc lập.",
    questions: [
      { field: "rice_portion", question: "Phần cơm vàng của bạn như thế nào?", options: ["Ít cơm", "Bình thường", "Nhiều cơm"] },
      { field: "milk_tea_sugar", question: "Trà sữa chọn mức đường bao nhiêu?", options: ["0%", "30%", "50%", "70%", "100%"] },
      { field: "cup_volume_ml", question: "Dung tích ly trà sữa?", options: ["350 ml", "500 ml", "700 ml"] },
    ],
    components: [
      ["vn_com_ga_vang", 180, [43, 73], "Cơm vàng", [37, 62, 17, 22]],
      ["vn_ga_luoc", 150, [35, 61], "Gà luộc", [36, 61, 11, 18]],
      ["vn_dua_leo", 35, [34, 29], "Dưa leo", [34, 29, 9, 10]],
      ["vn_rau_song", 20, [48, 36], "Rau răm", [48, 36, 11, 16]],
      ["vn_nuoc_mam_pha", 20, [21, 39], "Nước mắm", [21, 39, 8, 12]],
    ],
    extra: [["vn_tra_sua", 520, [78, 34], "Trà sữa", [78, 34, 14, 19]]],
  },
  {
    id: "bun_bo_hue", short_title: "Bún bò Huế", title: "Bún bò Huế (chân giò / tái)",
    image: "/samples/bun_bo_hue.webp", depth_image: "/samples/bun_bo_hue_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_bun_bo_hue", composite_g: 550,
    note: "VietTung04 nhận diện 99.7%! Sả ớt/mỡ nổi làm nước dùng béo hơn Phở bò — bỏ bớt nước dùng giảm ~88 kcal.",
    questions: [{ field: "broth_consumed", question: "Bạn có ăn hết phần nước dùng không?", options: ["Không", "Một phần", "Gần hết", "Toàn bộ"] }],
    components: [
      ["vn_bun_tuoi", 200, [48, 62], "Bún sợi to", [45, 58, 22, 22]],
      ["vn_thit_bo_xao", 85, [36, 46], "Thịt bò", [36, 46, 13, 14]],
      ["vn_cha_lua", 40, [60, 48], "Chả lụa", [60, 48, 10, 11]],
      ["vn_nuoc_dung_pho", 240, [50, 32], "Nước dùng", [45, 50, 27, 27]],
      ["vn_rau_song", 45, [80, 26], "Rau sống", [80, 26, 16, 18]],
    ],
  },
  {
    id: "banh_mi_caphe", short_title: "Bánh mì + Cà phê", title: "Bánh mì thịt + Cà phê sữa đá",
    image: "/samples/banh_mi_caphe.webp", depth_image: "/samples/banh_mi_caphe_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_banh_mi_thit", composite_g: 175,
    note: "Combo sáng quen thuộc: VietTung04 bắt Bánh mì 99.9% nhưng bỏ sót ly Cà phê sữa đá; Grounding DINO bắt đủ cả 2!",
    questions: [{ field: "condensed_milk", question: "Ly cà phê có sử dụng sữa đặc không?", options: ["Không", "Ít", "Bình thường", "Nhiều"] }],
    components: [["vn_banh_mi_thit", 175, [40, 56], "Bánh mì thịt", [42, 54, 24, 26]]],
    extra: [["vn_ca_phe_sua_da", 250, [78, 32], "Cà phê sữa đá", [78, 32, 13, 17]]],
  },
  {
    id: "banh_xeo", short_title: "Bánh xèo", title: "Bánh xèo miền Tây giòn",
    image: "/samples/banh_xeo.webp", depth_image: "/samples/banh_xeo_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_banh_xeo", composite_g: 220,
    note: "VietTung04 bắt đúng 99.7%. Vỏ chiên dầu + nước mắm pha quyết định sai số chính của món này.",
    questions: [
      { field: "cooking_oil", question: "Món này được chiên ngập dầu hay áp chảo?", options: ["Áp chảo / ít dầu", "Vừa", "Chiên ngập dầu", "Chưa rõ"] },
      { field: "fish_sauce_used", question: "Bạn có dùng hết nước mắm không?", options: ["Không", "Một phần", "Gần hết", "Toàn bộ"] },
    ],
    components: [
      ["vn_banh_xeo", 220, [36, 54], "Bánh xèo", [36, 54, 22, 24]],
      ["vn_rau_song", 60, [74, 34], "Rau cải xanh", [74, 34, 18, 22]],
      ["vn_nuoc_mam_pha", 25, [76, 72], "Nước mắm", [76, 72, 10, 12]],
    ],
  },
  {
    id: "goi_cuon", short_title: "Gỏi cuốn (×4)", title: "Gỏi cuốn tôm thịt (4 cuốn)",
    image: "/samples/goi_cuon.webp", depth_image: "/samples/goi_cuon_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_goi_cuon", composite_g: 320,
    note: "Lỗi thực tế v6: AI đếm mặc định 1 cuốn (80 g = 100 kcal) nhưng đĩa có 4 cuốn (320 g = 400 kcal) — hãy chọn số cuốn bên dưới!",
    questions: [{ field: "item_count", question: "Bạn đã ăn khoảng mấy cuốn?", options: ["1 cuốn", "2 cuốn", "3 cuốn", "4 cuốn", "6 cuốn"] }],
    components: [
      ["vn_goi_cuon", 80, [42, 52], "Gỏi cuốn", [42, 52, 24, 24]],
      ["vn_nuoc_mam_pha", 25, [78, 36], "Nước chấm", [78, 36, 12, 14]],
    ],
  },
  {
    id: "bun_dau", short_title: "Bún đậu", title: "Bún đậu mắm tôm mẹt",
    image: "/samples/bun_dau_mam_tom.webp", depth_image: "/samples/bun_dau_mam_tom_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_bun_dau_mam_tom", composite_g: 380,
    note: "VietTung04 bắt đúng 99.8%! Depth V2 tách rõ lá tía tô, chén mắm tôm, đậu phụ chiên và đũa tre.",
    questions: [],
    components: [
      ["vn_bun_tuoi", 130, [68, 52], "Bún lá", [68, 52, 14, 18]],
      ["vn_dau_phu", 90, [45, 28], "Đậu chiên", [45, 28, 18, 14]],
      ["vn_thit_heo_luoc", 75, [52, 72], "Thịt luộc", [52, 72, 14, 14]],
      ["vn_cha_lua", 45, [70, 68], "Chả cốm", [70, 68, 10, 12]],
      ["vn_rau_song", 40, [26, 58], "Tía tô & rau", [26, 58, 12, 20]],
    ],
  },
  {
    id: "trai_cay", short_title: "Trái cây (OOD)", title: "Đĩa 4 trái cây nhiệt đới (Sầu riêng, Xoài, Thanh long, Dưa hấu)",
    image: "/samples/trai_cay_nhiet_doi.webp", depth_image: "/samples/trai_cay_nhiet_doi_depth.webp",
    aspect: "4 / 3", is_vector_map: false,
    composite_id: "vn_sau_rieng", composite_g: 90,
    note: "Mẫu OOD trung thực: ViT-VN đoán nhầm 'Bánh pía' (24.2% — đã bị ngưỡng OOD 0.55 chặn!). Calo sầu riêng tính phần thịt ăn được (32%).",
    questions: [{ field: "edible_basis", question: "Khối lượng bạn ước tính là phần thịt ăn được hay cả vỏ/hạt?", options: ["Phần ăn được", "Cả vỏ/hạt"] }],
    components: [
      ["vn_sau_rieng", 90, [34, 34], "Sầu riêng", [34, 34, 16, 16]],
      ["vn_xoai", 120, [66, 36], "Xoài chín", [66, 36, 16, 16]],
      ["vn_thanh_long", 150, [36, 68], "Thanh long", [36, 68, 16, 16]],
      ["vn_dua_hau", 180, [66, 68], "Dưa hấu", [66, 68, 16, 16]],
    ],
  },
];

function buildSampleScans() {
  return SAMPLE_SPECS.map((s) => {
    const cf = FOOD_BY_ID.get(s.composite_id);
    const cc = calculateItem(cf, s.composite_g, "g");
    const items = s.components.map(([id, g, pin, label, region]) => ({
      ...calculateItem(FOOD_BY_ID.get(id), g, "g"),
      default_g: g, pin, pin_label: label, region, is_extra: false,
    }));
    const extras = (s.extra || []).map(([id, g, pin, label, region]) => ({
      ...calculateItem(FOOD_BY_ID.get(id), g, "g"),
      default_g: g, pin, pin_label: label, region, is_extra: true,
    }));
    return {
      id: s.id, short_title: s.short_title, title: s.title, image: s.image,
      depth_image: s.depth_image, aspect: s.aspect, is_vector_map: s.is_vector_map,
      note: s.note, questions: s.questions, composite: { ...cc, total_g: s.composite_g },
      items: [...items, ...extras],
    };
  });
}

function buildDiscrepancyCases() {
  return SAMPLE_SPECS.map((s) => {
    const cf = FOOD_BY_ID.get(s.composite_id);
    const cc = calculateItem(cf, s.composite_g, "g");
    const items = s.components.map(([id, g]) => calculateItem(FOOD_BY_ID.get(id), g, "g"));
    const extras = (s.extra || []).map(([id, g]) => calculateItem(FOOD_BY_ID.get(id), g, "g"));
    const ck = cc.nutrients.calories_kcal;
    const pk = sumOpt(items.map((x) => x.nutrients.calories_kcal), 1);
    const ek = sumOpt(extras.map((x) => x.nutrients.calories_kcal), 1);
    const delta = roundHalfUp(pk - ck, 1);
    return {
      title: s.title, note: s.note, composite: { ...cc, total_g: s.composite_g },
      components: items, extra: extras, components_kcal: pk, extra_kcal: ek,
      combined_kcal: roundHalfUp(pk + (ek || 0), 1), delta_kcal: delta,
      delta_pct: ck > 0 ? roundHalfUp((delta / ck) * 100, 1) : null,
    };
  });
}

function detectMagicFormat(headerB64) {
  if (!headerB64 || typeof headerB64 !== "string") return null;
  try {
    const buf = Buffer.from(headerB64, "base64");
    if (buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff) return "image/jpeg";
    if (buf.length >= 8 && buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47) return "image/png";
    if (buf.length >= 12 && buf.slice(0, 4).toString("ascii") === "RIFF" && buf.slice(8, 12).toString("ascii") === "WEBP") return "image/webp";
    if (buf.length >= 4 && buf.slice(0, 4).toString("ascii") === "GIF8") return "image/gif";
    if (buf.length >= 12 && buf.slice(4, 8).toString("ascii") === "ftyp") return "image/heic";
    return "unknown";
  } catch {
    return "invalid_base64";
  }
}

function evaluateImageQC(body) {
  const filename = String(body?.filename || "upload.jpg").slice(0, 120);
  const declaredMime = String(body?.mime_type || "").toLowerCase();
  const sizeBytes = Number(body?.size_bytes || 0);
  const width = Number(body?.width || 0);
  const height = Number(body?.height || 0);
  const meanL = body?.mean_luminance !== undefined && body?.mean_luminance !== null ? Number(body.mean_luminance) : null;
  const sharpVar = body?.laplacian_var !== undefined && body?.laplacian_var !== null ? Number(body.laplacian_var) : null;
  const overPct = body?.overexposed_pct !== undefined && body?.overexposed_pct !== null ? Number(body.overexposed_pct) : null;
  const underPct = body?.underexposed_pct !== undefined && body?.underexposed_pct !== null ? Number(body.underexposed_pct) : null;

  const detectedMime = detectMagicFormat(body?.header_b64);
  const allowedMimes = new Set(["image/jpeg", "image/png", "image/webp"]);
  const warnings = [];
  const errors = [];

  if (detectedMime === "unknown" || detectedMime === "invalid_base64") {
    errors.push("Magic bytes không khớp định dạng ảnh hợp lệ (JPEG/PNG/WebP).");
  } else if (detectedMime && !allowedMimes.has(detectedMime)) {
    warnings.push(`Định dạng thực tế là ${detectedMime} — nên chuyển sang JPEG/PNG/WebP trước khi phân tích.`);
  } else if (!detectedMime && declaredMime && !allowedMimes.has(declaredMime)) {
    warnings.push(`MIME khai báo '${declaredMime}' chưa được khuyến nghị.`);
  }
  if (sizeBytes > 10 * 1024 * 1024) errors.push("Kích thước ảnh vượt quá 10 MB.");
  if (sizeBytes <= 0) warnings.push("Không có thông tin kích thước file.");

  const minSide = Math.min(width, height);
  if (width <= 0 || height <= 0) errors.push("Thiếu kích thước pixel (width × height).");
  else if (minSide < 224) errors.push(`Độ phân giải quá thấp (${width}×${height}). Cần tối thiểu 224 px.`);
  else if (minSide < 480) warnings.push(`Độ phân giải hơi thấp (${width}×${height}). Nên ≥ 480 px để rõ món hơn.`);

  if (meanL !== null) {
    if (meanL < 55) warnings.push(`Ảnh hơi tối (mean L = ${Math.round(meanL)}). Nên chụp ở nơi sáng hơn.`);
    else if (meanL > 215) warnings.push(`Ảnh hơi cháy sáng (mean L = ${Math.round(meanL)}).`);
  }
  if (overPct !== null && overPct > 12) warnings.push(`Vùng cháy sáng chiếm ${overPct.toFixed(1)}% khung hình.`);
  if (underPct !== null && underPct > 25) warnings.push(`Vùng quá tối chiếm ${underPct.toFixed(1)}% khung hình.`);
  if (sharpVar !== null && sharpVar < 120) warnings.push(`Ảnh có dấu hiệu mờ (Laplacian var = ${Math.round(sharpVar)} < 120).`);

  const status = errors.length ? "rejected" : warnings.length ? "usable_with_warnings" : "pass";
  return {
    filename,
    status,
    verified_magic_format: detectedMime || declaredMime || null,
    size_bytes: sizeBytes,
    dimensions: { width, height },
    metrics: {
      mean_luminance: meanL,
      laplacian_var: sharpVar,
      overexposed_pct: overPct,
      underexposed_pct: underPct,
    },
    warnings,
    errors,
    ai_inference_status: "not_run_fail_closed",
    ai_note:
      "Server đã xác thực pixel & magic bytes thật. Chưa cấu hình GEMINI_API_KEY trên Vercel — nhấn nút 🤖 bên dưới để chạy AI nhận diện thật (ONNX Food-101 q4 ~57.6 MB) ngay trên điện thoại!",
    checked_at: new Date().toISOString(),
  };
}

function readJsonBody(req) {
  if (req.body && typeof req.body === "object") return Promise.resolve(req.body);
  return new Promise((resolve, reject) => {
    const chunks = [];
    req.on("data", (c) => chunks.push(c));
    req.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf-8");
        resolve(raw ? JSON.parse(raw) : {});
      } catch (e) {
        reject(e);
      }
    });
    req.on("error", reject);
  });
}

function sendJson(res, data, status = 200) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("X-Frame-Options", "DENY");
  res.setHeader("Referrer-Policy", "strict-origin-when-cross-origin");
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET,POST,OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  res.end(JSON.stringify(data, null, 2));
}

function isValidGs1(code) {
  const c = String(code || "").trim();
  if (!/^\d+$/.test(c) || ![8, 12, 13, 14].includes(c.length)) return false;
  const digits = c.split("").map(Number);
  const check = digits.pop();
  let sum = 0;
  for (let i = 0; i < digits.length; i++) sum += digits[digits.length - 1 - i] * (i % 2 === 0 ? 3 : 1);
  return check === (10 - (sum % 10)) % 10;
}

function optNum(val, scale = 1, dec = 2) {
  if (val === null || val === undefined || val === "") return null;
  const n = Number(val) * scale;
  if (Number.isNaN(n) || n < 0) return null;
  return roundHalfUp(n, dec);
}

async function lookupBarcodeOpenFoodFacts(code) {
  const c = String(code || "").trim();
  if (!isValidGs1(c)) return { status: 400, body: { error: { code: "INVALID_BARCODE", message: "Mã vạch không đúng độ dài hoặc checksum GS1 (EAN-8/UPC-A/EAN-13)." } } };
  const fields = "product_name,product_name_vi,brands,quantity,serving_size,serving_quantity,nutriments,image_front_small_url,nutriscore_grade";
  const url = `https://world.openfoodfacts.org/api/v2/product/${encodeURIComponent(c)}.json?fields=${fields}`;
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 8000);
    const resp = await fetch(url, { headers: { "User-Agent": "CaloLens/0.8 (nutrition lookup)" }, signal: ctrl.signal });
    clearTimeout(timer);
    if (resp.status === 404) return { status: 404, body: { error: { code: "PRODUCT_NOT_FOUND", message: `Không tìm thấy sản phẩm mã '${c}' trên Open Food Facts.` } } };
    if (!resp.ok) return { status: 502, body: { error: { code: "UPSTREAM_ERROR", message: `Open Food Facts HTTP ${resp.status}` } } };
    const data = await resp.json();
    if (data?.status !== 1 || !data?.product) {
      return { status: 404, body: { error: { code: "PRODUCT_NOT_FOUND", message: `Không tìm thấy sản phẩm mã '${c}' trên Open Food Facts.` } } };
    }
    const p = data.product;
    const n = p.nutriments || {};
    let sodiumMg = optNum(n.sodium_100g, 1000, 1);
    if (sodiumMg === null && n.salt_100g !== undefined && n.salt_100g !== null) sodiumMg = optNum(n.salt_100g, 393.4, 1);
    return {
      status: 200,
      body: {
        barcode: c,
        name: (p.product_name_vi || p.product_name || `Sản phẩm ${c}`).trim(),
        brand: p.brands ? String(p.brands).trim() : null,
        quantity: p.quantity ? String(p.quantity).trim() : null,
        serving_size: p.serving_size ? String(p.serving_size).trim() : null,
        serving_quantity_g: optNum(p.serving_quantity, 1, 1),
        nutriscore_grade: p.nutriscore_grade ? String(p.nutriscore_grade).trim().toLowerCase() : null,
        image_url: p.image_front_small_url || null,
        nutrients_per_100g: {
          calories_kcal: optNum(n["energy-kcal_100g"], 1, 1),
          protein_g: optNum(n.proteins_100g, 1, 2),
          carbs_g: optNum(n.carbohydrates_100g, 1, 2),
          fat_g: optNum(n.fat_100g, 1, 2),
          fiber_g: optNum(n.fiber_100g, 1, 2),
          sugar_g: optNum(n.sugars_100g, 1, 2),
          sodium_mg: sodiumMg,
        },
        data_source: "open_food_facts",
        source_record_id: "off-" + c,
        source_version: "openfoodfacts-api-v2",
        is_estimate: false,
      },
    };
  } catch (e) {
    return { status: 503, body: { error: { code: "BARCODE_SERVICE_UNAVAILABLE", message: `Không thể kết nối Open Food Facts: ${e.message || e}` } } };
  }
}

export default async function handler(req, res) {
  if (req.method === "OPTIONS") return sendJson(res, { ok: true }, 204);
  const url = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);
  const path = url.pathname;

  if (path === "/health") {
    return sendJson(res, {
      status: "ok",
      service: "CaloLens v2.0 (On-Device ONNX AI + Network-First SW + ZXing Barcode + Gemini Hook)",
      version: "2.3.0",
      environment: "vercel-production",
      seed_schema_version: SCHEMA_VERSION,
      foods_total: FOODS.length,
      assets: { real_webp_photos: WEBP_COUNT, depth_maps_webp: DEPTH_COUNT },
      features: [
        "pwa_offline", "real_food_webp_photos", "real_depth_anything_v2_maps",
        "depth_split_slider", "5_model_ai_lab", "grounding_dino_bboxes",
        "server_image_qc_magic_bytes", "canvas_pixel_qc", "segmentation_highlight_pins",
        "clarification_engine", "allergy_diet_badges", "saved_meal_combos",
        "manual_label_atwater_check", "stacked_macro_diary", "stats_week_month_year",
        "csv_excel_export", "json_dedup_backup",
        "micronutrient_who_reference", "print_pdf_report",
        "weekly_menu_share", "water_reminder_local", "storage_integrity_check",
        "android_twa_manifest", "png_maskable_icons", "voice_input_vi",
        "diary_meal_filter", "goal_presets",
        "privacy_policy_hosted", "onboarding_3_step", "meal_duplicate_and_notes",
        "full_10_depth_offline_cache", "undo_delete_toast", "og_social_meta",
        "play_store_assets_ready", "live_camera_stream", "offline_calc_fallback",
        "allergy_safe_day_planner", "api_shell_precache",
        "network_first_sw_fix", "on_device_onnx_food101", "zxing_barcode_fallback",
        "server_gemini_analyze_hook"
      ],
    });
  }
  if (path === "/ready") {
    return sendJson(res, {
      status: "degraded",
      checks: {
        nutrition_engine: "ok",
        clarification_engine: "ok",
        image_qc_endpoint: "ok",
        food_catalog: `ok:${FOODS.length}_items`,
        sample_photos: `ok:${WEBP_COUNT}_webp`,
        depth_maps: `ok:${DEPTH_COUNT}_webp`,
        supabase: "not_configured_in_preview",
        ai_vlm_provider: "not_configured",
        ai_model_version: "none",
      },
      note: "Vercel serves real WebP photos, real Depth Anything V2 maps, server Image QC, and deterministic nutrition API. Live cloud VLM requires GEMINI_API_KEY on FastAPI backend.",
    });
  }
  if (path === "/api/v1/models/status") {
    return sendJson(res, {
      active: { provider: "unconfigured", model_version: "none", configured: false, supports_multi_angle: false },
      offline_benchmarked_models: [
        "VietTung04/vit-l-16-food-classifier",
        "nateraw/food",
        "IDEA-Research/grounding-dino-tiny",
        "depth-anything/Depth-Anything-V2-Small-hf",
        "CreatorJarvis/FoodExtract-Vision-SmolVLM2-500M-fine-tune (rejected)",
      ],
      recommended_models: {
        gemini_default: "gemini-3.5-flash-lite",
        gemini_high_accuracy: "gemini-3.8-flash",
        openai_default: "gpt-4o-mini",
        legacy_warning: "gemini-2.0-flash is shut down; gemini-2.5-flash is deprecated.",
      },
      deployment: "vercel_v6_real_webp_cdn",
      warnings: ["Live VLM API key is not configured on this public deployment; AI Lab displays real measured offline benchmarks on the 4 real WebP photos."],
    });
  }
  if (path === "/api/v1/foods/categories") return sendJson(res, { items: buildCategories() });
  if (path === "/api/v1/foods/search") {
    const q = url.searchParams.get("q") || "";
    const limit = Math.min(50, Math.max(1, Number(url.searchParams.get("limit") || 20)));
    return sendJson(res, { query: q, items: searchFoods(q, limit), external_source: null });
  }
  if (path === "/api/v1/foods") {
    const cat = url.searchParams.get("category");
    const page = Math.max(1, Number(url.searchParams.get("page") || 1));
    const pageSize = Math.min(100, Math.max(1, Number(url.searchParams.get("page_size") || 20)));
    const filtered = cat ? FOODS.filter((f) => f.category === cat) : FOODS;
    const start = (page - 1) * pageSize;
    return sendJson(res, {
      items: filtered.slice(start, start + pageSize),
      pagination: { page, page_size: pageSize, total_items: filtered.length, total_pages: filtered.length ? Math.ceil(filtered.length / pageSize) : 0 },
    });
  }
  if (path === "/api/v1/ai/lab") return sendJson(res, AI_LAB_DATA);
  if (path === "/api/v1/hf/benchmark") return sendJson(res, HF_BENCHMARK_DATA);
  if (path === "/api/v1/sample-scans") return sendJson(res, { items: buildSampleScans(), is_demo_static: true });
  if (path === "/api/v1/discrepancy-demo") return sendJson(res, { items: buildDiscrepancyCases() });
  if (path.startsWith("/api/v1/barcode/")) {
    const code = decodeURIComponent(path.slice("/api/v1/barcode/".length).split("/")[0]);
    const out = await lookupBarcodeOpenFoodFacts(code);
    return sendJson(res, out.body, out.status);
  }
  if (path === "/api/v1/images/analyze" && req.method === "POST") {
    const gemKey = process.env.GEMINI_API_KEY || "";
    if (!gemKey) {
      return sendJson(res, {
        status: "unconfigured",
        provider: "none",
        message: "Server chưa cấu hình GEMINI_API_KEY — app tự chuyển sang model ONNX Food-101 chạy trực tiếp trên máy!",
      });
    }
    try {
      const body = await readJsonBody(req);
      const b64 = String(body?.image_b64 || "").replace(/^data:image\/[a-z+]+;base64,/i, "");
      const mime = String(body?.mime_type || "image/jpeg");
      if (!b64) return sendJson(res, { error: { code: "EMPTY_IMAGE", message: "image_b64 required" } }, 400);
      const apiUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent`;
      const prompt = "Identify Vietnamese/international food items in this photo. Return ONLY valid JSON: {\"items\":[{\"name_vi\":\"...\",\"estimated_grams\":number,\"confidence\":number}],\"note\":\"...\"}. Never invent nutrition numbers.";
      const gr = await fetch(apiUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": gemKey },
        body: JSON.stringify({
          contents: [{ parts: [{ text: prompt }, { inline_data: { mime_type: mime, data: b64 } }] }],
          generationConfig: { temperature: 0.1, responseMimeType: "application/json" },
        }),
      });
      if (!gr.ok) return sendJson(res, { status: "error", message: `Gemini HTTP ${gr.status}` }, 502);
      const gd = await gr.json();
      const rawTxt = gd?.candidates?.[0]?.content?.parts?.[0]?.text || "{}";
      const parsed = JSON.parse(rawTxt);
      return sendJson(res, { status: "ok", provider: "gemini-3.5-flash-lite", ...parsed });
    } catch (e) {
      return sendJson(res, { status: "error", message: String(e.message || e) }, 502);
    }
  }
  if (path === "/api/v1/images/qc" && req.method === "POST") {
    try {
      const body = await readJsonBody(req);
      return sendJson(res, evaluateImageQC(body));
    } catch (e) {
      return sendJson(res, { error: { code: "INVALID_QC_PAYLOAD", message: String(e.message || e) } }, 400);
    }
  }
  if (path.startsWith("/api/v1/foods/")) {
    const fid = decodeURIComponent(path.slice("/api/v1/foods/".length).split("/")[0]);
    const found = FOOD_BY_ID.get(fid);
    return found ? sendJson(res, found) : sendJson(res, { error: { code: "FOOD_NOT_FOUND", message: `Food '${fid}' was not found.` } }, 404);
  }
  if (path === "/api/v1/nutrition/calculate" && req.method === "POST") {
    try {
      const body = await readJsonBody(req);
      const reqItems = Array.isArray(body?.items) ? body.items : [];
      if (!reqItems.length) return sendJson(res, { error: { code: "INVALID_REQUEST", message: "items must not be empty." } }, 400);
      const results = reqItems.map((it) => {
        const f = FOOD_BY_ID.get(it.food_id);
        if (!f) throw new Error(`Food '${it.food_id}' was not found.`);
        return calculateItem(f, Number(it.quantity ?? 0), it.unit || "g", Number(it.scale_percent ?? 100), it.edible_basis || "edible");
      });
      return sendJson(res, {
        items: results,
        totals: {
          calories_kcal: sumOpt(results.map((r) => r.nutrients.calories_kcal), 1),
          protein_g: sumOpt(results.map((r) => r.nutrients.protein_g), 2),
          carbs_g: sumOpt(results.map((r) => r.nutrients.carbs_g), 2),
          fat_g: sumOpt(results.map((r) => r.nutrients.fat_g), 2),
          fiber_g: sumOpt(results.map((r) => r.nutrients.fiber_g), 2),
          sugar_g: sumOpt(results.map((r) => r.nutrients.sugar_g), 2),
          sodium_mg: sumOpt(results.map((r) => r.nutrients.sodium_mg), 2),
        },
      });
    } catch (e) {
      return sendJson(res, { error: { code: "CALCULATION_ERROR", message: String(e.message || e) } }, 400);
    }
  }
  if (path === "/api/v1/nutrition/clarify" && req.method === "POST") {
    try {
      const body = await readJsonBody(req);
      const reqItems = Array.isArray(body?.items) ? body.items : [];
      const answers = body?.answers && typeof body.answers === "object" ? body.answers : {};
      if (!reqItems.length) return sendJson(res, { error: { code: "INVALID_REQUEST", message: "items must not be empty." } }, 400);
      const results = reqItems.map((it) => {
        const f = FOOD_BY_ID.get(it.food_id);
        if (!f) throw new Error(`Food '${it.food_id}' was not found.`);
        return calculateItem(f, applyClarifyWeight(f.name_vi, Number(it.quantity ?? 0), answers), "g", 100, "edible");
      });
      return sendJson(res, { items: results, totals: { calories_kcal: sumOpt(results.map((r) => r.nutrients.calories_kcal), 1) } });
    } catch (e) {
      return sendJson(res, { error: { code: "CLARIFY_ERROR", message: String(e.message || e) } }, 400);
    }
  }
  if (path === "/api/v1/nutrition/ocr-parse" && req.method === "POST") {
    try {
      const body = await readJsonBody(req);
      const raw = String(body?.raw_text || "");
      if (!raw.trim()) return sendJson(res, { error: { code: "EMPTY_OCR_TEXT", message: "raw_text must not be empty." } }, 400);
      const lower = raw.toLowerCase();
      const warnings = [];
      const ext = (re) => {
        const m = raw.match(re);
        if (!m) return null;
        const v = Number(String(m[1]).replace(",", "."));
        return Number.isNaN(v) || v < 0 ? null : v;
      };
      let basisUnit = "per_serving";
      if (/per\s*100\s*ml|trên\s*100\s*ml|\/\s*100\s*ml/i.test(lower)) basisUnit = "per_100ml";
      else if (/per\s*100\s*g|trên\s*100\s*g|\/\s*100\s*g/i.test(lower)) basisUnit = "per_100g";
      else if (/per\s*package|mỗi\s*gói|cả\s*gói|nguyên\s*hộp/i.test(lower)) basisUnit = "per_package";
      const servingG = ext(/(?:serving\s*size|khẩu\s*phần)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*(?:g|ml)/i);
      const netG = ext(/(?:net\s*weight|khối\s*lượng\s*tịnh|khối\s*lượng)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*(?:g|ml)/i);
      let kcal = ext(/(?:energy|calories|năng\s*lượng|calo)[^\n\d]{0,20}([0-9]+(?:[.,][0-9]+)?)\s*kcal/i);
      const kj = ext(/(?:energy|năng\s*lượng)[^\n]{0,40}?([0-9]+(?:[.,][0-9]+)?)\s*kj\b/i);
      if (kcal === null && kj !== null) {
        kcal = roundHalfUp(kj / 4.184, 1);
        warnings.push("Chỉ tìm thấy đơn vị kJ; đã quy đổi sang kcal (kJ / 4.184).");
      } else if (kcal !== null && kj !== null) {
        const expKj = kcal * 4.184;
        if (Math.abs(kj - expKj) > Math.max(25, expKj * 0.15)) warnings.push("Giá trị kcal và kJ trên nhãn không nhất quán — vui lòng kiểm tra lại.");
      }
      const proteinG = ext(/(?:protein|chất\s*đạm|đạm)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g/i);
      const carbsG = ext(/(?:total\s*carbohydrates?|tổng\s*carbohydrate|carbohydrates?|carbs?|chất\s*bột\s*đường|tinh\s*bột|glucid)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g/i);
      const fatG = ext(/(?:total\s*fat|fat|chất\s*béo(?:\s*tổng\s*số)?|lipid)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g/i);
      const fiberG = ext(/(?:dietary\s*fiber|fiber|chất\s*xơ(?:\s*tổng\s*số)?)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g/i);
      const sugarG = ext(/(?:total\s*sugars?|sugars?|(?<!bột\s)đường(?:\s*tổng\s*số)?)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g/i);
      let sodiumMg = ext(/(?:sodium|natri)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*mg/i);
      if (sodiumMg === null) {
        const saltG = ext(/(?:salt|muối)[:\s]*([0-9]+(?:[.,][0-9]+)?)\s*g/i);
        if (saltG !== null) {
          sodiumMg = roundHalfUp(saltG * 393.4, 1);
          warnings.push("Đã quy đổi muối (g) sang natri (mg) theo hệ số 393.4.");
        }
      }
      if (kcal !== null && proteinG !== null && carbsG !== null && fatG !== null) {
        const est = proteinG * 4 + carbsG * 4 + fatG * 9;
        if (Math.abs(kcal - est) > Math.max(35, kcal * 0.25)) warnings.push(`Tổng năng lượng từ macros (~${Math.round(est)} kcal) lệch đáng kể so với nhãn (${kcal} kcal).`);
      }
      if (kcal === null) warnings.push("Không đọc được giá trị năng lượng (kcal/kJ); cần nhập thủ công.");
      return sendJson(res, {
        basis_unit: basisUnit,
        serving_size_g: servingG ?? netG,
        calories_kcal: kcal,
        energy_kj: kj,
        protein_g: proteinG,
        carbs_g: carbsG,
        fat_g: fatG,
        fiber_g: fiberG,
        sugar_g: sugarG,
        sodium_mg: sodiumMg,
        warnings,
        raw_text: raw,
      });
    } catch (e) {
      return sendJson(res, { error: { code: "OCR_PARSE_ERROR", message: String(e.message || e) } }, 400);
    }
  }
  if (path === "/api/v1/nutrition/before-after" && req.method === "POST") {
    try {
      const body = await readJsonBody(req);
      const beforeItems = Array.isArray(body?.before_items) ? body.before_items : [];
      const afterItems = Array.isArray(body?.after_items) ? body.after_items : [];
      if (!beforeItems.length) return sendJson(res, { error: { code: "INVALID_REQUEST", message: "before_items must not be empty." } }, 400);
      const afterByKey = new Map();
      for (const a of afterItems) afterByKey.set(normalizeVi(a?.name || ""), a);
      let reqConfirm = false;
      const items = beforeItems.map((b) => {
        const name = String(b?.name || "");
        const key = normalizeVi(name);
        const initG = Math.max(0, Number(b?.weight_g || 0));
        const a = afterByKey.get(key);
        if (!a) {
          reqConfirm = true;
          return { name, initial_weight_g: initG, remaining_weight_g: 0, non_edible_leftover_g: 0, estimated_consumed_g: initG, note: "Không thấy món này trong ảnh sau ăn — giả định đã dùng hết (cần xác nhận)." };
        }
        const remG = Math.max(0, Number(a?.weight_g || 0));
        const nonEdG = Math.max(0, Number(a?.non_edible_leftover_g || 0));
        const edibleRem = Math.max(0, remG - nonEdG);
        const consumedG = roundHalfUp(Math.max(0, initG - edibleRem), 2);
        let note = nonEdG > 0 ? "Đã trừ phần không ăn được (xương/vỏ/nước thừa)." : "Ước tính từ chênh lệch trước/sau.";
        if (remG > initG) { reqConfirm = true; note = "Khối lượng sau ăn lớn hơn trước ăn — vui lòng kiểm tra lại."; }
        return { name, initial_weight_g: initG, remaining_weight_g: remG, non_edible_leftover_g: nonEdG, estimated_consumed_g: consumedG, note };
      });
      return sendJson(res, { items, is_estimate: true, requires_confirmation: reqConfirm });
    } catch (e) {
      return sendJson(res, { error: { code: "BEFORE_AFTER_ERROR", message: String(e.message || e) } }, 400);
    }
  }

  return sendJson(res, { error: { code: "NOT_FOUND", message: `Route '${path}' not found.` } }, 404);
}
'''


def _dec_map(d: dict) -> dict[str, float]:
    return {k: float(v) for k, v in d.items()}


def build_ai_lab_payload() -> tuple[dict, dict]:
    hf_rep = json.loads((ROOT / "ai" / "evaluation" / "hf_viet_food_benchmark.json").read_text(encoding="utf-8"))
    mm_rep = json.loads((ROOT / "ai" / "evaluation" / "multi_model_benchmark.json").read_text(encoding="utf-8"))
    b10_rep = json.loads((ROOT / "ai" / "evaluation" / "batch_10_photos_benchmark.json").read_text(encoding="utf-8"))
    sc_path = ROOT / "ai" / "evaluation" / "dino_scoped_comparison.json"
    sc_rep = json.loads(sc_path.read_text(encoding="utf-8")) if sc_path.exists() else {"results": []}
    dp10_path = ROOT / "ai" / "evaluation" / "depth_10_photos.json"
    dp10_rep = json.loads(dp10_path.read_text(encoding="utf-8"))
    dp4_rep = json.loads((ROOT / "ai" / "evaluation" / "depth_benchmark.json").read_text(encoding="utf-8"))

    gd_by_img = {r["image"]: r for r in mm_rep["models"]["grounding_dino"]["results"]}
    sc_by_img = {r["image"]: r for r in sc_rep.get("results", [])}
    sm_by_img = {r["image"]: r for r in mm_rep["models"]["smolvlm2_vlm"]["results"]}
    dp_by_img = {r["image"]: r for r in dp10_rep["results"]}
    dp4_proxies = {r["image"]: r.get("region_proxies", []) for r in dp4_rep["results"]}

    hybrid_notes = {
        "com_ga_tra_sua.jpg": "ViT-VN đoán nhầm Xôi xéo (93.3%) & bỏ sót Trà sữa. Grounding DINO bắt đủ 'milk tea cup', 'herbs', 'cucumber', 'sauce bowl', 'rice' → Hybrid Router giữ độc lập Trà sữa và bật cảnh báo OOD!",
        "mi_quang.jpg": "VietTung04 bắt chính xác Mì Quảng (99.5% → 500 kcal); Grounding DINO bóc 8 thành phần; Depth V2 tách rõ bánh tráng/vành tô.",
        "com_tam_suon_trung.jpg": "VietTung04 bắt chính xác Cơm tấm (99.7% → 740 kcal); Grounding DINO tách mỡ hành, sườn, trứng, cà chua, nước mắm.",
        "pho_bo.jpg": "Cả VietTung04 (64.3%) và Food-101 (85.2%) đều bắt đúng Phở bò (440 kcal).",
        "banh_mi_caphe.jpg": "VietTung04 bắt Bánh mì 99.9% (sót cà phê); scoped Grounding DINO bắt đủ baguette (47%), coffee glass (43%), herbs (42%)!",
        "banh_xeo.jpg": "VietTung04 bắt Bánh xèo 99.7% (429 kcal). Food-101 nhầm omelette (99.4%). Scoped DINO giảm 15→4 boxes (vẫn nhầm coffee glass/baguette).",
        "bun_bo_hue.jpg": "VietTung04 bắt Bún bò Huế 99.7% (528 kcal). Food-101 nhầm ramen (74.2%).",
        "bun_dau_mam_tom.jpg": "VietTung04 bắt Bún đậu mắm tôm 99.8% (638 kcal). Depth V2 tách rõ tía tô, chén mắm tôm, đậu chiên & đũa!",
        "goi_cuon.jpg": "VietTung04 (97.8%) & Food-101 (99.1%) đều đúng! Nhưng default prior chỉ 1 cuốn (100 kcal) → v7/v8 bật câu hỏi item_count (4 cuốn = 400 kcal).",
        "trai_cay_nhiet_doi.jpg": "OOD độ tin cậy thấp: ViT-VN đoán Bánh pía 24.2% (< ngưỡng 55% → bị chặn cảnh báo OOD!). Scoped DINO sạch nhiễu, chỉ giữ watermelon (66%).",
    }

    images = [
        "com_ga_tra_sua.jpg",
        "mi_quang.jpg",
        "com_tam_suon_trung.jpg",
        "pho_bo.jpg",
        "banh_mi_caphe.jpg",
        "banh_xeo.jpg",
        "bun_bo_hue.jpg",
        "bun_dau_mam_tom.jpg",
        "goi_cuon.jpg",
        "trai_cay_nhiet_doi.jpg",
    ]
    per_image = {}
    for im in images:
        rec = b10_rep["per_image"][im]
        gt = rec["ground_truth"]
        vn = rec["vn_vit"]
        f1 = rec["food101"]
        gd_src = sc_by_img.get(im) or gd_by_img.get(im)
        sm = sm_by_img.get(im)
        dp = dp_by_img.get(im)
        if gd_src and "detections" in gd_src:
            dets = gd_src["detections"][:8]
            gd_lat = gd_src["latency_ms"]
            gd_cnt = gd_src["detections_count"]
        else:
            gd_b = rec["grounding_dino"]
            dets = []
            gd_lat = gd_b["latency_ms"]
            gd_cnt = gd_b["count"]

        per_image[im] = {
            "vn_vit": {
                "in_taxonomy": gt["in_taxonomy"],
                "match": vn["top1_ok"],
                "latency_ms": vn["latency_ms"],
                "kcal": vn["det_kcal"],
                "g": vn["det_prior_g"],
                "top_k": [
                    {"label": t["raw_label"], "name_vi": t["name_vi"], "score": t["prob"]}
                    for t in vn["top3"]
                ],
            },
            "food101": {
                "latency_ms": f1["latency_ms"],
                "top_k": [{"label": t["label"], "score": t["prob"]} for t in f1["top3"]],
            },
            "grounding_dino": {
                "latency_ms": gd_lat,
                "detections_count": gd_cnt,
                "detections": dets,
                "tags": rec["grounding_dino"].get("top_unique", []),
            },
            "smolvlm2": (
                {"latency_ms": sm["latency_ms"], "raw_output": sm["raw_output"]}
                if sm
                else {"latency_ms": 0, "raw_output": "Không chạy (đã loại ở benchmark 4 ảnh: food_items: [] cả 4/4)"}
            ),
            "depth_v2": (
                {
                    "model_id": dp10_rep["model_id"],
                    "depth_map_asset": dp["depth_map_asset"],
                    "latency_ms": dp["latency_ms"],
                    "raw_range": dp["raw_range"],
                    "norm_stats": dp["norm_stats"],
                    "region_proxies": dp4_proxies.get(im, []),
                    "metric_scale_calibrated": False,
                    "caveat": dp["caveat"],
                }
                if dp
                else None
            ),
            "hybrid_note": hybrid_notes[im],
        }
    return {"images": images, "models_count": 5, "per_image": per_image}, hf_rep


def main() -> None:
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (PUBLIC_DIR / "samples").mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    raw_foods = [
        [
            f["food_id"],
            f["name_vi"],
            f.get("name_en"),
            f.get("aliases", []),
            f["category"],
            f.get("preparation_method"),
            1 if f.get("is_cooked", True) else 0,
            1 if f.get("is_composite_dish", False) else 0,
            f["edible_portion_ratio"],
            f.get("density_g_per_ml"),
            f.get("calories_kcal"),
            f.get("protein_g"),
            f.get("carbs_g"),
            f.get("fat_g"),
            f.get("fiber_g"),
            f.get("sugar_g"),
            f.get("sodium_mg"),
            f["source_version"],
            [[u["unit"], u["label_vi"], u["grams_per_unit"]] for u in f.get("serving_units", [])],
        ]
        for f in data["foods"]
    ]

    ai_lab, hf_rep = build_ai_lab_payload()

    # Copy static assets
    shutil.copyfile(HTML_PATH, PUBLIC_DIR / "index.html")
    (PUBLIC_DIR / "icon.svg").write_text(ICON_SVG, encoding="utf-8")
    for png_name in ("icon-192.png", "icon-512.png", "icon-512-maskable.png", "feature-graphic.png"):
        png_src = ASSETS_DIR / png_name
        if png_src.exists():
            shutil.copyfile(png_src, PUBLIC_DIR / png_name)
    (PUBLIC_DIR / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://calolens-v6.vercel.app/sitemap.xml\n",
        encoding="utf-8",
    )
    (PUBLIC_DIR / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        "<url><loc>https://calolens-v6.vercel.app/</loc></url>"
        "<url><loc>https://calolens-v6.vercel.app/privacy</loc></url>"
        "</urlset>\n",
        encoding="utf-8",
    )
    well_known = PUBLIC_DIR / ".well-known"
    well_known.mkdir(parents=True, exist_ok=True)
    (well_known / "assetlinks.json").write_text(json.dumps(ASSETLINKS, indent=2), encoding="utf-8")
    privacy_dir = PUBLIC_DIR / "privacy"
    privacy_dir.mkdir(parents=True, exist_ok=True)
    (privacy_dir / "index.html").write_text(PRIVACY_HTML, encoding="utf-8")
    (PUBLIC_DIR / "manifest.webmanifest").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=2), encoding="utf-8")
    (PUBLIC_DIR / "sw.js").write_text(SW_JS, encoding="utf-8")

    webp_count = 0
    depth_count = 0
    for p in sorted(SAMPLES_DIR.iterdir()):
        if p.suffix in {".webp", ".svg"}:
            shutil.copyfile(p, PUBLIC_DIR / "samples" / p.name)
            if p.suffix == ".webp":
                if p.stem.endswith("_depth"):
                    depth_count += 1
                else:
                    webp_count += 1

    broth_by_dish = {k: _dec_map(v) for k, v in _BROTH_MULTIPLIERS_BY_DISH.items()}
    replacements = {
        "__SCHEMA_VERSION__": json.dumps(data["schema_version"]),
        "__CATEGORIES__": json.dumps(data["categories"], ensure_ascii=False, separators=(",", ":")),
        "__RAW_FOODS__": json.dumps(raw_foods, ensure_ascii=False, separators=(",", ":")),
        "__AI_LAB_DATA__": json.dumps(ai_lab, ensure_ascii=False, separators=(",", ":")),
        "__HF_BENCHMARK_DATA__": json.dumps(hf_rep, ensure_ascii=False, separators=(",", ":")),
        "__WEBP_COUNT__": str(webp_count),
        "__DEPTH_COUNT__": str(depth_count),
        "__PORTION_MULTIPLIERS__": json.dumps(_dec_map(_PORTION_MULTIPLIERS), ensure_ascii=False),
        "__CONSUMED_MULTIPLIERS__": json.dumps(_dec_map(_CONSUMED_MULTIPLIERS), ensure_ascii=False),
        "__DEFAULT_BROTH_MULT__": json.dumps(_dec_map(_DEFAULT_BROTH_MULTIPLIERS), ensure_ascii=False),
        "__BROTH_MULT_BY_DISH__": json.dumps(broth_by_dish, ensure_ascii=False),
        "__MILK_TEA_SUGAR_MULT__": json.dumps(_dec_map(_MILK_TEA_SUGAR_MULTIPLIERS), ensure_ascii=False),
        "__CONDENSED_MILK_MULT__": json.dumps(_dec_map(_CONDENSED_MILK_MULTIPLIERS), ensure_ascii=False),
        "__COOKING_OIL_MULT__": json.dumps(_dec_map(_COOKING_OIL_MULTIPLIERS), ensure_ascii=False),
        "__HIGH_WASTE_FRUITS__": json.dumps(_dec_map(_HIGH_WASTE_FRUITS), ensure_ascii=False),
        "__UNCERTAIN__": json.dumps(sorted(_UNCERTAIN_ANSWERS), ensure_ascii=False),
    }

    api_js = API_TEMPLATE
    for k, v in replacements.items():
        api_js = api_js.replace(k, v)
    (API_DIR / "index.js").write_text(api_js, encoding="utf-8")

    (DIST_DIR / "package.json").write_text(
        json.dumps(
            {"name": "calolens-v6", "private": True, "type": "module", "engines": {"node": "24.x"}},
            indent=2,
        ),
        encoding="utf-8",
    )
    (DIST_DIR / "vercel.json").write_text(json.dumps(VERCEL_JSON, indent=2), encoding="utf-8")

    total_bytes = sum(f.stat().st_size for f in DIST_DIR.rglob("*") if f.is_file())
    print(
        f"Built {DIST_DIR} ({total_bytes:,} bytes total | {len(raw_foods)} foods | "
        f"{webp_count} real WebP photos | {depth_count} Depth Anything V2 maps)"
    )


if __name__ == "__main__":
    main()
