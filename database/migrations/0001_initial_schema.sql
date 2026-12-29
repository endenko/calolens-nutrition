-- CaloLens Initial Schema — 28 Tables (Supabase PostgreSQL)
-- Conventions: UUID PKs, numeric for nutrition values, timestamptz, RLS enabled in 0002_rls_policies.sql.

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- 01. profiles
CREATE TABLE IF NOT EXISTS profiles (
    id UUID PRIMARY KEY,
    display_name TEXT,
    email TEXT UNIQUE,
    timezone TEXT NOT NULL DEFAULT 'Asia/Ho_Chi_Minh',
    preferred_locale TEXT NOT NULL DEFAULT 'vi-VN',
    age INTEGER CHECK (age IS NULL OR (age >= 1 AND age <= 120)),
    height_cm NUMERIC(6, 2) CHECK (height_cm IS NULL OR height_cm > 0),
    weight_kg NUMERIC(6, 2) CHECK (weight_kg IS NULL OR weight_kg > 0),
    activity_level TEXT,
    neutral_diary_mode BOOLEAN NOT NULL DEFAULT FALSE,
    is_guest BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 02. nutrition_goals
CREATE TABLE IF NOT EXISTS nutrition_goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    daily_calories_kcal NUMERIC(10, 2) CHECK (daily_calories_kcal IS NULL OR daily_calories_kcal >= 0),
    protein_g NUMERIC(8, 2) CHECK (protein_g IS NULL OR protein_g >= 0),
    carbs_g NUMERIC(8, 2) CHECK (carbs_g IS NULL OR carbs_g >= 0),
    fat_g NUMERIC(8, 2) CHECK (fat_g IS NULL OR fat_g >= 0),
    fiber_g NUMERIC(8, 2) CHECK (fiber_g IS NULL OR fiber_g >= 0),
    water_ml NUMERIC(8, 2) CHECK (water_ml IS NULL OR water_ml >= 0),
    goal_type TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 03. dietary_preferences
CREATE TABLE IF NOT EXISTS dietary_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES profiles(id) ON DELETE CASCADE,
    is_vegetarian BOOLEAN NOT NULL DEFAULT FALSE,
    is_vegan BOOLEAN NOT NULL DEFAULT FALSE,
    allergies TEXT[] NOT NULL DEFAULT '{}',
    disliked_foods TEXT[] NOT NULL DEFAULT '{}',
    dietary_tags TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 04. food_categories
CREATE TABLE IF NOT EXISTS food_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    name_vi TEXT NOT NULL,
    name_en TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 05. foods
CREATE TABLE IF NOT EXISTS foods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT UNIQUE,
    category_id UUID REFERENCES food_categories(id) ON DELETE SET NULL,
    owner_user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
    name_vi TEXT NOT NULL,
    name_en TEXT,
    preparation_method TEXT,
    is_cooked BOOLEAN NOT NULL DEFAULT TRUE,
    edible_portion_ratio NUMERIC(5, 4) NOT NULL DEFAULT 1.0000 CHECK (edible_portion_ratio > 0 AND edible_portion_ratio <= 1),
    density_g_per_ml NUMERIC(8, 4) CHECK (density_g_per_ml IS NULL OR density_g_per_ml > 0),
    is_composite_dish BOOLEAN NOT NULL DEFAULT FALSE,
    is_public BOOLEAN NOT NULL DEFAULT TRUE,
    verification_status TEXT NOT NULL DEFAULT 'pending_review' CHECK (verification_status IN ('verified', 'pending_review', 'user_provided')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 06. food_aliases
CREATE TABLE IF NOT EXISTS food_aliases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    food_id UUID NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    alias_name TEXT NOT NULL,
    region TEXT,
    locale TEXT NOT NULL DEFAULT 'vi-VN',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 07. nutrition_sources
CREATE TABLE IF NOT EXISTS nutrition_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    license TEXT,
    source_url TEXT,
    attribution TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 08. food_nutrients (missing values MUST remain NULL)
CREATE TABLE IF NOT EXISTS food_nutrients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    food_id UUID NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    source_id UUID NOT NULL REFERENCES nutrition_sources(id) ON DELETE RESTRICT,
    source_record_id TEXT NOT NULL,
    source_version TEXT NOT NULL,
    calories_kcal NUMERIC(10, 3) CHECK (calories_kcal IS NULL OR calories_kcal >= 0),
    protein_g NUMERIC(10, 3) CHECK (protein_g IS NULL OR protein_g >= 0),
    carbs_g NUMERIC(10, 3) CHECK (carbs_g IS NULL OR carbs_g >= 0),
    fat_g NUMERIC(10, 3) CHECK (fat_g IS NULL OR fat_g >= 0),
    fiber_g NUMERIC(10, 3) CHECK (fiber_g IS NULL OR fiber_g >= 0),
    sugar_g NUMERIC(10, 3) CHECK (sugar_g IS NULL OR sugar_g >= 0),
    sodium_mg NUMERIC(10, 3) CHECK (sodium_mg IS NULL OR sodium_mg >= 0),
    is_primary BOOLEAN NOT NULL DEFAULT TRUE,
    last_verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 09. serving_units
CREATE TABLE IF NOT EXISTS serving_units (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    food_id UUID NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    unit TEXT NOT NULL CHECK (unit IN ('g', 'kg', 'ml', 'bowl', 'plate', 'cup', 'spoon', 'piece', 'slice', 'package')),
    label_vi TEXT NOT NULL,
    grams_per_unit NUMERIC(10, 3) NOT NULL CHECK (grams_per_unit > 0),
    source TEXT NOT NULL,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 10. recipes
CREATE TABLE IF NOT EXISTS recipes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    servings NUMERIC(6, 2) NOT NULL DEFAULT 1 CHECK (servings > 0),
    cooked_yield_g NUMERIC(10, 2) CHECK (cooked_yield_g IS NULL OR cooked_yield_g > 0),
    instructions TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 11. recipe_ingredients
CREATE TABLE IF NOT EXISTS recipe_ingredients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    recipe_id UUID NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
    food_id UUID REFERENCES foods(id) ON DELETE SET NULL,
    ingredient_name TEXT NOT NULL,
    weight_g NUMERIC(10, 3) NOT NULL CHECK (weight_g >= 0),
    calories_kcal NUMERIC(10, 3),
    protein_g NUMERIC(10, 3),
    carbs_g NUMERIC(10, 3),
    fat_g NUMERIC(10, 3),
    fiber_g NUMERIC(10, 3),
    sugar_g NUMERIC(10, 3),
    sodium_mg NUMERIC(10, 3),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 12. meals (user-confirmed entries ONLY; unconfirmed AI scans live in food_scans)
CREATE TABLE IF NOT EXISTS meals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    client_id TEXT,
    meal_type TEXT NOT NULL CHECK (meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')),
    title TEXT,
    consumed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    photo_storage_path TEXT,
    total_calories_kcal NUMERIC(10, 3),
    total_protein_g NUMERIC(10, 3),
    total_carbs_g NUMERIC(10, 3),
    total_fat_g NUMERIC(10, 3),
    total_fiber_g NUMERIC(10, 3),
    total_sugar_g NUMERIC(10, 3),
    total_sodium_mg NUMERIC(10, 3),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, client_id)
);

-- 13. meal_items (immutable nutrition snapshot per confirmed item)
CREATE TABLE IF NOT EXISTS meal_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    meal_id UUID NOT NULL REFERENCES meals(id) ON DELETE CASCADE,
    food_id UUID REFERENCES foods(id) ON DELETE SET NULL,
    item_name TEXT NOT NULL,
    edible_weight_g NUMERIC(10, 3) NOT NULL CHECK (edible_weight_g >= 0),
    serving_unit TEXT NOT NULL DEFAULT 'g',
    estimation_method TEXT NOT NULL DEFAULT 'user_measured',
    is_estimate BOOLEAN NOT NULL DEFAULT TRUE,
    snapshot_calories_kcal NUMERIC(10, 3),
    snapshot_protein_g NUMERIC(10, 3),
    snapshot_carbs_g NUMERIC(10, 3),
    snapshot_fat_g NUMERIC(10, 3),
    snapshot_fiber_g NUMERIC(10, 3),
    snapshot_sugar_g NUMERIC(10, 3),
    snapshot_sodium_mg NUMERIC(10, 3),
    snapshot_source_record_id TEXT,
    snapshot_source_version TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 14. food_scans
CREATE TABLE IF NOT EXISTS food_scans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    status TEXT NOT NULL CHECK (status IN ('queued', 'processing', 'needs_confirmation', 'confirmed', 'failed')),
    scan_mode TEXT NOT NULL DEFAULT 'multi_food',
    meal_type TEXT CHECK (meal_type IS NULL OR meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')),
    photo_storage_path TEXT,
    secondary_photo_path TEXT,
    image_quality_status TEXT,
    confirmed_meal_id UUID REFERENCES meals(id) ON DELETE SET NULL,
    idempotency_key TEXT,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, idempotency_key)
);

-- 25. model_versions (declared before scan_predictions FK)
CREATE TABLE IF NOT EXISTS model_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_name TEXT NOT NULL,
    version TEXT NOT NULL,
    task_type TEXT NOT NULL,
    provider TEXT,
    license TEXT,
    notes TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (model_name, version)
);

-- 15. scan_predictions
CREATE TABLE IF NOT EXISTS scan_predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scan_id UUID NOT NULL REFERENCES food_scans(id) ON DELETE CASCADE,
    model_version_id UUID REFERENCES model_versions(id) ON DELETE SET NULL,
    matched_food_id UUID REFERENCES foods(id) ON DELETE SET NULL,
    predicted_name TEXT NOT NULL,
    alternative_names TEXT[] NOT NULL DEFAULT '{}',
    counting_strategy TEXT NOT NULL DEFAULT 'ingredient_breakdown' CHECK (counting_strategy IN ('composite_dish', 'ingredient_breakdown')),
    bbox_json JSONB,
    mask_ref TEXT,
    recognition_confidence NUMERIC(5, 4) CHECK (recognition_confidence IS NULL OR (recognition_confidence >= 0 AND recognition_confidence <= 1)),
    raw_model_output JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 16. portion_estimates
CREATE TABLE IF NOT EXISTS portion_estimates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prediction_id UUID NOT NULL REFERENCES scan_predictions(id) ON DELETE CASCADE,
    estimated_weight_g NUMERIC(10, 3) NOT NULL CHECK (estimated_weight_g >= 0),
    lower_weight_g NUMERIC(10, 3) NOT NULL CHECK (lower_weight_g >= 0),
    upper_weight_g NUMERIC(10, 3) NOT NULL CHECK (upper_weight_g >= lower_weight_g),
    measurement_unit TEXT NOT NULL DEFAULT 'g',
    estimation_method TEXT NOT NULL,
    uncertainty_level TEXT NOT NULL CHECK (uncertainty_level IN ('low', 'medium', 'high')),
    assumptions_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    requires_clarification BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 17. user_corrections
CREATE TABLE IF NOT EXISTS user_corrections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    prediction_id UUID REFERENCES scan_predictions(id) ON DELETE SET NULL,
    original_food_name TEXT,
    corrected_food_name TEXT NOT NULL,
    original_weight_g NUMERIC(10, 3),
    corrected_weight_g NUMERIC(10, 3) NOT NULL CHECK (corrected_weight_g >= 0),
    serving_unit TEXT NOT NULL DEFAULT 'g',
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 18. packaged_products
CREATE TABLE IF NOT EXISTS packaged_products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    food_id UUID REFERENCES foods(id) ON DELETE SET NULL,
    product_name TEXT NOT NULL,
    manufacturer TEXT,
    net_weight_g NUMERIC(10, 3),
    serving_size_g NUMERIC(10, 3),
    servings_per_package NUMERIC(8, 2),
    source TEXT NOT NULL,
    verification_status TEXT NOT NULL DEFAULT 'pending_review',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 19. barcode_records
CREATE TABLE IF NOT EXISTS barcode_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES packaged_products(id) ON DELETE CASCADE,
    barcode TEXT NOT NULL UNIQUE,
    barcode_format TEXT NOT NULL,
    raw_source_payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 20. nutrition_label_scans
CREATE TABLE IF NOT EXISTS nutrition_label_scans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    product_id UUID REFERENCES packaged_products(id) ON DELETE SET NULL,
    photo_storage_path TEXT,
    basis_unit TEXT NOT NULL CHECK (basis_unit IN ('per_100g', 'per_100ml', 'per_serving', 'per_package')),
    raw_ocr_text TEXT NOT NULL,
    raw_parsed_json JSONB NOT NULL,
    verified_json JSONB,
    warnings_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    user_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 21. favorite_foods
CREATE TABLE IF NOT EXISTS favorite_foods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    food_id UUID NOT NULL REFERENCES foods(id) ON DELETE CASCADE,
    default_weight_g NUMERIC(10, 3),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, food_id)
);

-- 22. water_logs
CREATE TABLE IF NOT EXISTS water_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    amount_ml NUMERIC(10, 2) NOT NULL CHECK (amount_ml > 0),
    logged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 23. weight_logs
CREATE TABLE IF NOT EXISTS weight_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    weight_kg NUMERIC(6, 2) NOT NULL CHECK (weight_kg > 0),
    logged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 24. notifications
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'general',
    read_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 26. feedback
CREATE TABLE IF NOT EXISTS feedback (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
    category TEXT NOT NULL,
    message TEXT NOT NULL,
    app_version TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 27. audit_logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 28. user_consents
CREATE TABLE IF NOT EXISTS user_consents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    consent_type TEXT NOT NULL CHECK (consent_type IN ('model_training', 'analytics', 'personal_memory', 'cloud_sync')),
    granted BOOLEAN NOT NULL DEFAULT FALSE,
    policy_version TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, consent_type)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_foods_name_vi_trgm ON foods USING gin (unaccent(lower(name_vi)) gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_food_aliases_trgm ON food_aliases USING gin (unaccent(lower(alias_name)) gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_meals_user_consumed ON meals (user_id, consumed_at DESC);
CREATE INDEX IF NOT EXISTS idx_food_scans_user_created ON food_scans (user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_water_logs_user_logged ON water_logs (user_id, logged_at DESC);
CREATE INDEX IF NOT EXISTS idx_weight_logs_user_logged ON weight_logs (user_id, logged_at DESC);
CREATE INDEX IF NOT EXISTS idx_user_corrections_user ON user_corrections (user_id, created_at DESC);
