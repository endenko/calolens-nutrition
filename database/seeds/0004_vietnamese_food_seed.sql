-- CaloLens Vietnamese Food Categories & Source Seed (PostgreSQL)
-- Keeps unverified micronutrients as NULL; marks curated seed values as pending_review
-- until validated against official Vietnam FCT / USDA FDC records.

INSERT INTO food_categories (slug, name_vi, name_en, sort_order) VALUES
    ('rice', 'Cơm', 'Rice Dishes', 1),
    ('vermicelli', 'Bún', 'Rice Vermicelli', 2),
    ('noodles', 'Mì', 'Noodles', 3),
    ('pho', 'Phở', 'Pho', 4),
    ('banh_mi', 'Bánh mì', 'Banh Mi', 5),
    ('central_specialties', 'Đặc sản miền Trung', 'Central Specialties', 6),
    ('snacks', 'Món ăn vặt', 'Snacks', 7),
    ('drinks', 'Đồ uống', 'Beverages', 8),
    ('seafood', 'Hải sản', 'Seafood', 9),
    ('meat', 'Thịt', 'Meat & Poultry', 10),
    ('vegetables', 'Rau củ', 'Vegetables', 11),
    ('fruits', 'Trái cây', 'Fruits', 12),
    ('condiments', 'Gia vị', 'Condiments & Sauces', 13),
    ('vegetarian', 'Món chay', 'Vegetarian', 14),
    ('fast_food', 'Thức ăn nhanh', 'Fast Food', 15),
    ('packaged', 'Đồ đóng gói', 'Packaged Foods', 16)
ON CONFLICT (slug) DO NOTHING;

INSERT INTO nutrition_sources (code, name, version, license, source_url, attribution) VALUES
    ('usda_fdc', 'USDA FoodData Central', '2024-10', 'CC0-1.0', 'https://fdc.nal.usda.gov/', 'U.S. Department of Agriculture'),
    ('open_food_facts', 'Open Food Facts', 'live', 'ODbL-1.0', 'https://world.openfoodfacts.org/', 'Open Food Facts contributors'),
    ('calolens_vn_seed', 'CaloLens Curated Vietnamese Reference Seed', '0.1.0-pending-review', 'internal-seed', NULL, 'Reference estimates pending verification against official Vietnamese FCT')
ON CONFLICT (code) DO NOTHING;
