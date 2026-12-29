-- CaloLens Row Level Security (RLS) & Storage Policies
-- Enforces strict per-user isolation on all private tables and private storage buckets.

-- Enable RLS on all user-private tables
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE nutrition_goals ENABLE ROW LEVEL SECURITY;
ALTER TABLE dietary_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipes ENABLE ROW LEVEL SECURITY;
ALTER TABLE recipe_ingredients ENABLE ROW LEVEL SECURITY;
ALTER TABLE meals ENABLE ROW LEVEL SECURITY;
ALTER TABLE meal_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_scans ENABLE ROW LEVEL SECURITY;
ALTER TABLE scan_predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE portion_estimates ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_corrections ENABLE ROW LEVEL SECURITY;
ALTER TABLE nutrition_label_scans ENABLE ROW LEVEL SECURITY;
ALTER TABLE favorite_foods ENABLE ROW LEVEL SECURITY;
ALTER TABLE water_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE weight_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE feedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_consents ENABLE ROW LEVEL SECURITY;

-- Enable RLS on catalog tables (public read-only, admin/service_role writes)
ALTER TABLE food_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE foods ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_aliases ENABLE ROW LEVEL SECURITY;
ALTER TABLE nutrition_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE food_nutrients ENABLE ROW LEVEL SECURITY;
ALTER TABLE serving_units ENABLE ROW LEVEL SECURITY;
ALTER TABLE packaged_products ENABLE ROW LEVEL SECURITY;
ALTER TABLE barcode_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE model_versions ENABLE ROW LEVEL SECURITY;

-- Owner-only policies
CREATE POLICY profiles_owner_all ON profiles
    FOR ALL USING (id = auth.uid()) WITH CHECK (id = auth.uid());

CREATE POLICY nutrition_goals_owner_all ON nutrition_goals
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY dietary_preferences_owner_all ON dietary_preferences
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY recipes_owner_all ON recipes
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY recipe_ingredients_owner_all ON recipe_ingredients
    FOR ALL
    USING (EXISTS (SELECT 1 FROM recipes r WHERE r.id = recipe_ingredients.recipe_id AND r.user_id = auth.uid()))
    WITH CHECK (EXISTS (SELECT 1 FROM recipes r WHERE r.id = recipe_ingredients.recipe_id AND r.user_id = auth.uid()));

CREATE POLICY meals_owner_all ON meals
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY meal_items_owner_all ON meal_items
    FOR ALL
    USING (EXISTS (SELECT 1 FROM meals m WHERE m.id = meal_items.meal_id AND m.user_id = auth.uid()))
    WITH CHECK (EXISTS (SELECT 1 FROM meals m WHERE m.id = meal_items.meal_id AND m.user_id = auth.uid()));

CREATE POLICY food_scans_owner_all ON food_scans
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY scan_predictions_owner_all ON scan_predictions
    FOR ALL
    USING (EXISTS (SELECT 1 FROM food_scans s WHERE s.id = scan_predictions.scan_id AND s.user_id = auth.uid()))
    WITH CHECK (EXISTS (SELECT 1 FROM food_scans s WHERE s.id = scan_predictions.scan_id AND s.user_id = auth.uid()));

CREATE POLICY portion_estimates_owner_all ON portion_estimates
    FOR ALL
    USING (
        EXISTS (
            SELECT 1 FROM scan_predictions p
            JOIN food_scans s ON s.id = p.scan_id
            WHERE p.id = portion_estimates.prediction_id AND s.user_id = auth.uid()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM scan_predictions p
            JOIN food_scans s ON s.id = p.scan_id
            WHERE p.id = portion_estimates.prediction_id AND s.user_id = auth.uid()
        )
    );

CREATE POLICY user_corrections_owner_all ON user_corrections
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY nutrition_label_scans_owner_all ON nutrition_label_scans
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY favorite_foods_owner_all ON favorite_foods
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY water_logs_owner_all ON water_logs
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY weight_logs_owner_all ON weight_logs
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY notifications_owner_all ON notifications
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

CREATE POLICY feedback_owner_insert_read ON feedback
    FOR SELECT USING (user_id = auth.uid());
CREATE POLICY feedback_owner_insert ON feedback
    FOR INSERT WITH CHECK (user_id = auth.uid() OR user_id IS NULL);

CREATE POLICY user_consents_owner_all ON user_consents
    FOR ALL USING (user_id = auth.uid()) WITH CHECK (user_id = auth.uid());

-- Audit logs: no public access (service_role only)
CREATE POLICY audit_logs_deny_all ON audit_logs
    FOR ALL USING (FALSE) WITH CHECK (FALSE);

-- Foods: public rows readable by all; custom rows only by owner
CREATE POLICY foods_read_public_or_own ON foods
    FOR SELECT USING (is_public = TRUE OR owner_user_id = auth.uid());
CREATE POLICY foods_manage_own ON foods
    FOR INSERT WITH CHECK (is_public = FALSE AND owner_user_id = auth.uid());
CREATE POLICY foods_update_own ON foods
    FOR UPDATE USING (is_public = FALSE AND owner_user_id = auth.uid())
    WITH CHECK (is_public = FALSE AND owner_user_id = auth.uid());
CREATE POLICY foods_delete_own ON foods
    FOR DELETE USING (is_public = FALSE AND owner_user_id = auth.uid());

-- Public read-only catalog policies
CREATE POLICY food_categories_read_all ON food_categories FOR SELECT USING (TRUE);
CREATE POLICY food_aliases_read_all ON food_aliases FOR SELECT USING (TRUE);
CREATE POLICY nutrition_sources_read_all ON nutrition_sources FOR SELECT USING (TRUE);
CREATE POLICY food_nutrients_read_all ON food_nutrients FOR SELECT USING (TRUE);
CREATE POLICY serving_units_read_all ON serving_units FOR SELECT USING (TRUE);
CREATE POLICY packaged_products_read_all ON packaged_products FOR SELECT USING (TRUE);
CREATE POLICY barcode_records_read_all ON barcode_records FOR SELECT USING (TRUE);
CREATE POLICY model_versions_read_all ON model_versions FOR SELECT USING (TRUE);

-- Supabase Private Storage Policies (meal-photos, nutrition-labels)
-- Path format: {user_id}/{record_id}/{filename}
CREATE POLICY meal_photos_owner_select ON storage.objects
    FOR SELECT USING (bucket_id = 'meal-photos' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY meal_photos_owner_insert ON storage.objects
    FOR INSERT WITH CHECK (bucket_id = 'meal-photos' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY meal_photos_owner_delete ON storage.objects
    FOR DELETE USING (bucket_id = 'meal-photos' AND (storage.foldername(name))[1] = auth.uid()::text);

CREATE POLICY nutrition_labels_owner_select ON storage.objects
    FOR SELECT USING (bucket_id = 'nutrition-labels' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY nutrition_labels_owner_insert ON storage.objects
    FOR INSERT WITH CHECK (bucket_id = 'nutrition-labels' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY nutrition_labels_owner_delete ON storage.objects
    FOR DELETE USING (bucket_id = 'nutrition-labels' AND (storage.foldername(name))[1] = auth.uid()::text);
