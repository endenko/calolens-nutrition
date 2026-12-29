---
title: Database Relationships & Indexing
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - database
  - relationships
  - indexing
dependencies:
  - Tables
related_files:
  - docs/CaloLens-Vault/04-Database/ERD.md
verification_status: reviewed
---

# Relationships & Indexing Strategy

- **Khóa ngoại quan trọng:**
  - `meals.user_id -> profiles.id ON DELETE CASCADE`
  - `meal_items.meal_id -> meals.id ON DELETE CASCADE`
  - `meal_items.food_id -> foods.id ON DELETE SET NULL` (giữ lại lịch sử nhờ snapshot dinh dưỡng)
  - `food_nutrients.food_id -> foods.id`, `food_nutrients.source_id -> nutrition_sources.id`
  - `scan_predictions.scan_id -> food_scans.id ON DELETE CASCADE`
  - `portion_estimates.prediction_id -> scan_predictions.id ON DELETE CASCADE`
  - `user_corrections.prediction_id -> scan_predictions.id ON DELETE SET NULL`
  - `barcode_records.product_id -> packaged_products.id`
- **Chỉ mục ưu tiên (Phase 03/04):**
  - GIN trigram / `unaccent` index trên `foods(name_vi, name_en)` và `food_aliases(alias_name)` cho tìm kiếm không dấu.
  - B-tree index trên `meals(user_id, consumed_at DESC)`, `food_scans(user_id, created_at DESC)`, `water_logs(user_id, logged_at DESC)`.
  - Unique index trên `barcode_records(barcode)` và `favorite_foods(user_id, food_id)`.
- **Tránh đếm trùng món chính/nguyên liệu:** Cột `counting_strategy` trên `scan_predictions` (`composite_dish` | `ingredient_breakdown`).

Liên kết: [[ERD]] · [[Tables]] · [[Nutrition-Matching]]
