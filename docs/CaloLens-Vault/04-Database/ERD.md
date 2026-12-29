---
title: Database ERD
status: draft
phase: phase-01
created: 2026-12-27
updated: 2026-12-27
tags:
  - database
  - erd
dependencies:
  - Database-Architecture
related_files:
  - docs/CaloLens-Vault/04-Database/Tables.md
  - docs/CaloLens-Vault/04-Database/Relationships.md
verification_status: reviewed
---

# Entity-Relationship Diagram (28 bảng)

```mermaid
erDiagram
    PROFILES ||--o{ NUTRITION_GOALS : configures
    PROFILES ||--o| DIETARY_PREFERENCES : sets
    PROFILES ||--o{ USER_CONSENTS : grants
    PROFILES ||--o{ NOTIFICATIONS : receives
    PROFILES ||--o{ MEALS : records
    PROFILES ||--o{ FOOD_SCANS : submits
    PROFILES ||--o{ RECIPES : creates
    PROFILES ||--o{ FAVORITE_FOODS : saves
    PROFILES ||--o{ USER_CORRECTIONS : submits
    PROFILES ||--o{ WATER_LOGS : tracks
    PROFILES ||--o{ WEIGHT_LOGS : logs
    PROFILES ||--o{ NUTRITION_LABEL_SCANS : scans
    PROFILES ||--o{ FEEDBACK : sends
    PROFILES ||--o{ AUDIT_LOGS : triggers

    FOOD_CATEGORIES ||--o{ FOODS : categorizes
    FOODS ||--o{ FOOD_ALIASES : identifies
    FOODS ||--o{ FOOD_NUTRIENTS : contains
    NUTRITION_SOURCES ||--o{ FOOD_NUTRIENTS : supplies
    FOODS ||--o{ SERVING_UNITS : supports
    FOODS ||--o{ FAVORITE_FOODS : bookmarked
    FOODS ||--o{ RECIPE_INGREDIENTS : supplies
    FOODS ||--o{ MEAL_ITEMS : references
    FOODS ||--o| PACKAGED_PRODUCTS : links

    PACKAGED_PRODUCTS ||--o{ BARCODE_RECORDS : maps
    PACKAGED_PRODUCTS ||--o{ NUTRITION_LABEL_SCANS : verifies

    RECIPES ||--o{ RECIPE_INGREDIENTS : includes
    MEALS ||--o{ MEAL_ITEMS : contains

    FOOD_SCANS ||--o{ SCAN_PREDICTIONS : produces
    MODEL_VERSIONS ||--o{ SCAN_PREDICTIONS : versions
    SCAN_PREDICTIONS ||--o{ PORTION_ESTIMATES : estimates
    SCAN_PREDICTIONS ||--o{ USER_CORRECTIONS : receives
    PORTION_ESTIMATES ||--o{ MEAL_ITEMS : initializes
```

Chi tiết từng bảng xem tại [[Tables]] và khóa ngoại/chỉ mục tại [[Relationships]].
