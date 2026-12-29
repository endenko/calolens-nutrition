-- Dual-user RLS Isolation Verification Script (Phase 03)
-- Execute against a Supabase / PostgreSQL instance with 0001 and 0002 applied.

BEGIN;

-- Create two isolated test users
INSERT INTO profiles (id, display_name, email) VALUES
    ('11111111-1111-1111-1111-111111111111', 'Test User A', 'user_a@test.local'),
    ('22222222-2222-2222-2222-222222222222', 'Test User B', 'user_b@test.local')
ON CONFLICT (id) DO NOTHING;

INSERT INTO meals (id, user_id, meal_type, title, total_calories_kcal) VALUES
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '11111111-1111-1111-1111-111111111111', 'lunch', 'User A Meal', 500),
    ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '22222222-2222-2222-2222-222222222222', 'dinner', 'User B Meal', 600)
ON CONFLICT (id) DO NOTHING;

-- Simulate authenticated session as User A
SET LOCAL ROLE authenticated;
SET LOCAL "request.jwt.claims" = '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}';

-- User A MUST see exactly 1 meal (their own)
DO $$
DECLARE cnt INTEGER;
BEGIN
    SELECT COUNT(*) INTO cnt FROM meals;
    IF cnt <> 1 THEN
        RAISE EXCEPTION 'RLS VIOLATION: User A saw % meals instead of 1', cnt;
    END IF;
    SELECT COUNT(*) INTO cnt FROM meals WHERE id = 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb';
    IF cnt <> 0 THEN
        RAISE EXCEPTION 'RLS VIOLATION: User A can read User B meal';
    END IF;
END $$;

ROLLBACK;
