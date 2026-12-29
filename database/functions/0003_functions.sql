-- CaloLens Helper Functions (Supabase PostgreSQL)

-- Diacritic-insensitive Vietnamese food search
CREATE OR REPLACE FUNCTION search_foods_unaccent(query_text TEXT, max_results INTEGER DEFAULT 20)
RETURNS TABLE (
    id UUID,
    name_vi TEXT,
    name_en TEXT,
    is_cooked BOOLEAN,
    is_composite_dish BOOLEAN,
    verification_status TEXT
)
LANGUAGE sql STABLE AS $$
    SELECT DISTINCT f.id, f.name_vi, f.name_en, f.is_cooked, f.is_composite_dish, f.verification_status
    FROM foods f
    LEFT JOIN food_aliases a ON a.food_id = f.id
    WHERE (f.is_public = TRUE OR f.owner_user_id = auth.uid())
      AND (
          unaccent(lower(f.name_vi)) ILIKE '%' || unaccent(lower(query_text)) || '%'
          OR unaccent(lower(COALESCE(f.name_en, ''))) ILIKE '%' || unaccent(lower(query_text)) || '%'
          OR unaccent(lower(COALESCE(a.alias_name, ''))) ILIKE '%' || unaccent(lower(query_text)) || '%'
      )
    ORDER BY f.name_vi
    LIMIT max_results;
$$;

-- Daily nutrition summary respecting user timezone
CREATE OR REPLACE FUNCTION daily_nutrition_summary(target_user_id UUID, target_date DATE, user_tz TEXT DEFAULT 'Asia/Ho_Chi_Minh')
RETURNS TABLE (
    meal_count BIGINT,
    calories_kcal NUMERIC,
    protein_g NUMERIC,
    carbs_g NUMERIC,
    fat_g NUMERIC,
    fiber_g NUMERIC
)
LANGUAGE sql STABLE AS $$
    SELECT
        COUNT(m.id) AS meal_count,
        SUM(m.total_calories_kcal) AS calories_kcal,
        SUM(m.total_protein_g) AS protein_g,
        SUM(m.total_carbs_g) AS carbs_g,
        SUM(m.total_fat_g) AS fat_g,
        SUM(m.total_fiber_g) AS fiber_g
    FROM meals m
    WHERE m.user_id = target_user_id
      AND target_user_id = auth.uid()
      AND (m.consumed_at AT TIME ZONE user_tz)::DATE = target_date;
$$;
