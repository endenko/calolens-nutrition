# Graph Report - Project(2)Stillinthinking  (2026-12-30)

## Corpus Check
- 314 files · ~214,215 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 54 file(s) not represented in the graph (top: (none) 54)

## Summary
- 2356 nodes · 4816 edges · 160 communities (127 shown, 33 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 277 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1badd994`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- food.py
- SQLiteStore
- backend
- app_colors.dart
- dependencies
- sqlite_store.py
- nutrition_preferences_screen.dart
- project.yml
- v1/nutrition.py
- steps
- metrics
- confirm_scan
- AI Pipeline & Nutrition Rules
- with
- home_dashboard_screen.dart
- nutrition_calculator.py
- verify_food
- test_health.py
- test_v23_integrity.py
- AGENTS.md — CaloLens Development Agent Operating Guide
- rules
- test_vlm_pipeline_upgrade.py
- onboarding_screen.dart
- barcode_lookup.py
- Design System
- app_config.dart
- weekly_statistics_screen.dart
- Session XXX — [Title]
- steps
- worker.js
- Memory Maintenance
- offline_food_catalog.dart
- holdout_accuracy_test.py
- RateLimitMiddleware
- hybrid_router.py
- FoodItemPrediction
- interfaces.py
- data_export_account_screen.dart
- ImagePayload
- CaloLens Datasets
- Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit
- food_item_card.dart
- compare_before_after_meal
- app.js
- ServingConversion
- Model-Evaluation.md
- package:flutter/material.dart
- ai_clarification_screen.dart
- test_scans_portion_clarify.py
- local_database.dart
- app_router.dart
- meals.py
- food_detection_overlay.dart
- build
- food_search_screen.dart
- ../../core/theme/app_spacing.dart
- calculate_daily_totals
- vietnamese_search.py
- Nutrition-API.md
- CaloLens Web Administration Dashboard
- infrastructure/README.md
- api_contracts_and_testing.md
- architecture_and_database.md
- FoodRecognitionProvider
- project_overview.md
- tech_stack_and_conventions.md
- calolens-backend
- Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0
- test_ai_research.py
- test_upgrades.py
- SecurityHeadersMiddleware
- app_spacing.dart
- services
- meal_card.dart
- api_client.dart
- nutrition_label_ocr_screen.dart
- test_vietnamese_catalog_112.py
- HuggingFaceLocalProvider
- test_upgrades.py
- create_app
- run_experiment.py
- ../../core/constants/app_colors.dart
- register_exception_handlers
- AppError
- Session 022 — CaloLens v1.6
- AuthenticatedUser
- recipe_analyzer_screen.dart
- Hướng dẫn cài đặt các công cụ còn thiếu (Windows)
- external_nutrition.py
- SegmentationModel
- validate_manifest_records
- Current-Progress.md
- barcode_scanner_screen.dart
- test_pwa_android_release.py
- Session 017 — CaloLens v1.1
- Session 018 — CaloLens v1.2
- json
- logging.py
- HealthResponse
- ai_nutrition_assistant_screen.dart
- HuggingFaceInferenceProvider
- Functional-Requirements.md
- Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB)
- ConsumerState
- re
- splitter.py
- Session 005 — Multi-Dish Accuracy Upgrades & Calorie Discrepancy Test
- food_detail_screen.dart
- Screen-Inventory.md
- Food Detection
- Session 013 — CaloLens v7
- food_search_input.dart
- Security-Policies.md
- ai_camera_scanner_screen.dart
- CaloLens — AI Nutrition & Food Scanner (v2.2.0)
- validate_barcode
- Vietnamese Food Dataset
- Test-Plan.md
- Phase-01.md
- main.dart
- Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)
- Session 020 — CaloLens v1.4
- Session 015 — CaloLens v9
- parse_nutrition_label_text
- test_depth_volume_hybrid_and_experiments_config
- Session 019 — CaloLens v1.3 & Android APK / AAB
- Session 026 — CaloLens v2.1.0 (Phone Root-Cause Fixes & Real ONNX q4)
- SAMMaskRefiner
- Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)
- CaloLens Android APK & Google Play (CH Play) Guide
- CaloLens — AI Nutrition & Food Scanner
- test_v25_features.py
- Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ
- Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật
- v1/auth.py
- package:flutter_riverpod/flutter_riverpod.dart
- app_theme.dart
- Food Classification
- Session 014 — CaloLens v8
- Session 027 — CaloLens v2.2.0
- Model Evaluation Protocol
- Current Status & Limitations (2026-12-30 — CaloLens v2.5.0)
- delete_scan
- Session 001 — Phase 01 Foundation
- Session 028 — CaloLens v2.3.0
- Food Segmentation

## God Nodes (most connected - your core abstractions)
1. `SQLiteStore` - 126 edges
2. `FoodAnalysisResponse` - 61 edges
3. `AuthenticatedUser` - 53 edges
4. `AppError` - 51 edges
5. `FoodItemPrediction` - 40 edges
6. `create_app()` - 38 edges
7. `FoodRecognitionProvider` - 35 edges
8. `ImagePayload` - 33 edges
9. `NutrientProfile` - 27 edges
10. `calculate_food_macros()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Quản lý lỗi & khả năng quan sát` --references--> `AppError`  [INFERRED]
  docs/CaloLens-Vault/02-Architecture/Backend-Architecture.md → backend/app/core/errors.py
- `Session 002 — Phases 02 to 12 Full Implementation` --references--> `SQLiteStore`  [INFERRED]
  docs/CaloLens-Vault/10-Session-Logs/Session-002-Phases-02-to-12.md → backend/app/repositories/sqlite_store.py
- `Hướng tiếp cận` --references--> `DetectedFoodInstance`  [INFERRED]
  docs/CaloLens-Vault/03-AI-Research/Food-Segmentation.md → ai/inference/interfaces.py
- `Kiểm soát chi phí AI & hạ tầng` --references--> `Settings`  [INFERRED]
  docs/CaloLens-Vault/02-Architecture/Deployment-Architecture.md → backend/app/core/config.py
- `Food Analysis & OCR API` --references--> `FoodAnalysisResponse`  [INFERRED]
  docs/CaloLens-Vault/05-API/Food-Analysis-API.md → backend/app/schemas/analysis.py

## Import Cycles
- None detected.

## Communities (160 total, 33 thin omitted)

### Community 0 - "food.py"
Cohesion: 0.09
Nodes (17): create_custom_food(), CustomFoodRequest, get_food(), get_food_nutrition(), get_food_servings(), list_food_categories(), list_foods(), lookup_barcode() (+9 more)

### Community 1 - "SQLiteStore"
Cohesion: 0.11
Nodes (5): _dec_str(), _now_iso(), _opt_dec(), SQLiteStore, test_idempotent_seed_sync_preserves_verified_rows_and_adds_new_foods()

### Community 2 - "backend"
Cohesion: 0.05
Nodes (39): build, container_name, env_file, environment, healthcheck, ports, restart, volumes (+31 more)

### Community 3 - "app_colors.dart"
Cohesion: 0.11
Nodes (17): accentOrange, accentYellow, AppColors, backgroundCream, carbs, cardWhite, darkBackground, deepForest (+9 more)

### Community 4 - "dependencies"
Cohesion: 0.07
Nodes (28): dependencies, camera, dio, drift, fl_chart, flutter, flutter_riverpod, go_router (+20 more)

### Community 5 - "sqlite_store.py"
Cohesion: 0.10
Nodes (8): AssistantQueryRequest, CorrectionRequest, FeedbackRequest, get_memory_suggestions(), query_assistant(), submit_correction(), submit_feedback(), build_personal_suggestions()

### Community 6 - "nutrition_preferences_screen.dart"
Cohesion: 0.09
Nodes (13): build, build, build, build, build, createState, _neutralDiaryMode, NutritionPreferencesScreen (+5 more)

### Community 7 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 8 - "v1/nutrition.py"
Cohesion: 0.29
Nodes (8): _calculate_items(), calculate_nutrition(), CalculateItemRequest, CalculateMealRequest, get_daily_nutrition(), get_monthly_nutrition(), get_weekly_nutrition(), recalculate_nutrition()

### Community 9 - "steps"
Cohesion: 0.09
Nodes (24): name, runs-on, steps, run, jobs, backend, mobile, defaults (+16 more)

### Community 10 - "metrics"
Cohesion: 0.09
Nodes (21): experiments, goal, id, method, status, metrics, calories, detection (+13 more)

### Community 11 - "confirm_scan"
Cohesion: 0.19
Nodes (15): before_after_scan(), BeforeAfterRequest, clarify_scan(), ClarifyScanRequest, confirm_scan(), ConfirmScanRequest, create_scan(), get_models_status() (+7 more)

### Community 12 - "AI Pipeline & Nutrition Rules"
Cohesion: 0.15
Nodes (9): DepthSummary, HybridInferenceResult, PortionEstimate, VLMFoodHypothesis, fuse_hybrid_outputs(), estimate_volume_from_mask_depth(), Depth Estimation, Ràng buộc khoa học (+1 more)

### Community 13 - "with"
Cohesion: 0.07
Nodes (29): default, description, type, defaults, runs-on, steps, run, build_aab (+21 more)

### Community 14 - "home_dashboard_screen.dart"
Cohesion: 0.07
Nodes (23): _asDouble, _calories, _carbs, createState, _error, _fat, _fiber, initState (+15 more)

### Community 15 - "nutrition_calculator.py"
Cohesion: 0.13
Nodes (19): FoodNutritionRecord, NutrientProfile, NutritionCalculationResult, calculate_consumed_portion(), calculate_estimation_range(), calculate_food_calories(), calculate_food_macros(), calculate_meal_totals() (+11 more)

### Community 16 - "verify_food"
Cohesion: 0.18
Nodes (9): admin_list_audit_logs(), admin_list_feedback(), admin_list_model_versions(), admin_overview(), admin_register_model_version(), ModelVersionRequest, require_admin(), verify_food() (+1 more)

### Community 17 - "test_health.py"
Cohesion: 0.36
Nodes (6): _client(), test_health_endpoint_returns_ok_and_request_id(), test_health_propagates_incoming_request_id(), test_openapi_schema_exposes_all_versioned_routes(), test_protected_endpoint_requires_auth(), test_ready_reports_honest_configuration_status()

### Community 18 - "test_v23_integrity.py"
Cohesion: 0.18
Nodes (7): test_camera_dom_elements_static_inside_cam_box(), test_food101_to_vi_mappings_all_exist(), test_ocr_vietnamese_circular_29_labels(), test_seed_catalog_invariants(), test_version_parity_current(), Nâng cấp đã triển khai, Session 029 — CaloLens v2.4.0

### Community 19 - "AGENTS.md — CaloLens Development Agent Operating Guide"
Cohesion: 0.25
Nodes (7): 1. Session Startup Checklist, 2. Three-Tool Development Workflow, 3. Hard Architectural Invariants, 4. 30 Mandatory Development Rules, 5. Verification Commands (Windows PowerShell 5.1), 6. Phase Completion Report Template, AGENTS.md — CaloLens Development Agent Operating Guide

### Community 20 - "rules"
Cohesion: 0.29
Nodes (6): include, linter, rules, avoid_print, prefer_const_constructors, prefer_final_locals

### Community 21 - "test_vlm_pipeline_upgrade.py"
Cohesion: 0.07
Nodes (20): _resolve_provider(), _extract_json_block(), GeminiVisionProvider, get_recognition_provider(), _map_http_error(), OpenAIVisionProvider, _sanitize_vlm_payload(), _make_large_jpeg() (+12 more)

### Community 22 - "onboarding_screen.dart"
Cohesion: 0.17
Nodes (11): chips, _controller, createState, description, dispose, icon, OnboardingScreen, _OnboardingScreenState (+3 more)

### Community 23 - "barcode_lookup.py"
Cohesion: 0.10
Nodes (12): is_valid_gs1_barcode(), lookup_open_food_facts(), _opt_float(), parse_off_product(), test_gs1_barcode_validation(), test_parse_off_product_preserves_missing_as_none_and_converts_salt(), test_parse_off_product_returns_none_when_not_found(), test_food_item_rejects_weight_outside_range() (+4 more)

### Community 24 - "Design System"
Cohesion: 0.29
Nodes (7): Camera Scanner & Kết quả quét, Chỉnh khẩu phần & Thống kê, Design System, Home Dashboard & Nhật ký, Thanh điều hướng chính (5 vị trí), Typography & Spacing, UI Mockups tham chiếu

### Community 25 - "app_config.dart"
Cohesion: 0.33
Nodes (4): apiBaseUrl, AppConfig, supabaseAnonKey, supabaseUrl

### Community 26 - "weekly_statistics_screen.dart"
Cohesion: 0.12
Nodes (13): _avgKcal, build, createState, initState, _loading, _loadStats, _macroPct, _preset (+5 more)

### Community 27 - "Session XXX — [Title]"
Cohesion: 0.33
Nodes (6): Bước tiếp theo, Công việc đã làm, Hạn chế & Rủi ro phát hiện, Kiểm thử & Xác minh thực tế, Session XXX — [Title], Trạng thái công cụ

### Community 28 - "steps"
Cohesion: 0.09
Nodes (22): runs-on, steps, GH_TOKEN, jobs, build-twa, name, on, push (+14 more)

### Community 29 - "worker.js"
Cohesion: 0.10
Nodes (32): AI_LAB_DATA, applyClarifyWeight(), BROTH_MULT_BY_DISH, buildCategories(), buildDiscrepancyCases(), buildSampleScans(), calculateItem(), CATEGORIES (+24 more)

### Community 30 - "Memory Maintenance"
Cohesion: 0.33
Nodes (5): Add/update threshold, Discovery Model, Maintenance Actions, Memory Maintenance, Style

### Community 31 - "offline_food_catalog.dart"
Cohesion: 0.06
Nodes (23): addMeal, addWaterMl, clearAll, deleteMeal, exportAll, instance, loadMeals, loadWaterMl (+15 more)

### Community 32 - "holdout_accuracy_test.py"
Cohesion: 0.07
Nodes (21): main(), colorize_depth(), compute_region_proxies(), load_dino_boxes(), main(), colorize_depth(), main(), compute_pixel_qc() (+13 more)

### Community 33 - "RateLimitMiddleware"
Cohesion: 0.21
Nodes (6): RateLimitMiddleware, 6 bước triển khai, Phase 12 — Testing, Optimization & Deployment, Kiểm thử & Xác minh, Lỗi phát hiện & đã sửa, Session 003 — Full Audit, Bug Fixes & Verification

### Community 34 - "hybrid_router.py"
Cohesion: 0.11
Nodes (12): build_analysis_from_hf_predictions(), map_hf_label_to_catalog(), normalize_hf_label(), fuse_multi_model_predictions(), HybridFusionDecision, map_english_object_to_vn(), _make_jpeg_bytes(), test_scan_endpoint_enriches_hf_predictions_deterministically() (+4 more)

### Community 35 - "FoodItemPrediction"
Cohesion: 0.11
Nodes (16): ClarificationQuestion, FoodAnalysisResponse, FoodItemPrediction, apply_clarification_answers(), _parse_custom_number(), RuleBasedClarificationEngine, _StubProvider, test_clarification_engine_handles_all_fields_and_skips() (+8 more)

### Community 36 - "interfaces.py"
Cohesion: 0.16
Nodes (4): YOLOSegmentationAdapter, BoundingBox, DetectedFoodInstance, attach_mask_ref()

### Community 37 - "data_export_account_screen.dart"
Cohesion: 0.15
Nodes (10): accessTokenProvider, build, createState, DataExportAccountScreen, _DataExportAccountScreenState, _deleteAccount, _error, _exportData (+2 more)

### Community 38 - "ImagePayload"
Cohesion: 0.12
Nodes (4): _prepare_vlm_payload(), ImagePayload, UnconfiguredFoodRecognitionProvider, _RecordingMultiAngleProvider

### Community 40 - "Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit"
Cohesion: 0.40
Nodes (5): Kết quả thực đo 4 dòng AI (đều `apache-2.0`, chạy thật trên CPU `torch 2.16.0+cpu`, `transformers 5.27.1`), Lỗi giao diện & dữ liệu phát hiện qua chụp màn hình Edge thật (đã sửa 5/5), Mục tiêu, Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit, Xác minh

### Community 41 - "food_item_card.dart"
Cohesion: 0.05
Nodes (34): build, CalorieProgressRing, consumedKcal, neutralMode, size, targetKcal, build, caloriesKcal (+26 more)

### Community 42 - "compare_before_after_meal"
Cohesion: 0.33
Nodes (3): compare_before_after_meal(), test_before_after_excludes_non_edible_and_flags_anomaly(), test_ocr_parser_vietnamese_comma_and_kj_conversion()

### Community 43 - "app.js"
Cohesion: 0.64
Nodes (9): adminHeaders(), fetchJson(), loadAudit(), loadFeedback(), loadFoods(), loadModels(), loadOverviewAndHealth(), refreshAll() (+1 more)

### Community 44 - "ServingConversion"
Cohesion: 0.11
Nodes (16): ServingConversion, convert_serving_to_grams(), test_150_catalog_covers_all_38_hf_classes_and_atwater_clean(), test_serving_conversion_requires_density_or_documented_factor(), Backend Architecture (FastAPI), Phân tầng mô-đun, Quản lý lỗi & khả năng quan sát, Động cơ tính dinh dưỡng xác định (`nutrition_calculator.py`) (+8 more)

### Community 45 - "Model-Evaluation.md"
Cohesion: 0.11
Nodes (17): AI Architecture (Hybrid Computer Vision + Multimodal AI), Chiến lược MVP vs Nghiên cứu, Pipeline suy luận tổng thể, Các luồng kiến trúc cốt lõi, System Architecture, Sơ đồ tổng thể, Experiment Results, Nutrition Matching (+9 more)

### Community 46 - "package:flutter/material.dart"
Cohesion: 0.07
Nodes (18): AppTypography, buildTextTheme, numeric, RegisterScreen, build, GallerySelectionScreen, build, FavoriteFoodsScreen (+10 more)

### Community 47 - "ai_clarification_screen.dart"
Cohesion: 0.06
Nodes (31): AiCameraScannerScreen, _AiCameraScannerScreenState, AiClarificationScreen, _AiClarificationScreenState, build, createState, _ricePortion, build (+23 more)

### Community 48 - "test_scans_portion_clarify.py"
Cohesion: 0.18
Nodes (10): estimate_by_reference_object(), estimate_by_segmentation_area(), estimate_by_serving_prior(), estimate_multi_angle(), estimate_user_assisted(), estimate_with_monocular_depth(), PortionEstimateResult, test_anti_double_counting_and_six_portion_strategies() (+2 more)

### Community 49 - "local_database.dart"
Cohesion: 0.06
Nodes (29): amountMl, attempts, consumedAt, createdAt, edibleWeightG, entityId, entityType, foodId (+21 more)

### Community 51 - "meals.py"
Cohesion: 0.16
Nodes (9): _compute_totals_from_items(), create_meal(), CreateMealRequest, delete_meal(), get_meal(), list_meals(), MealItemInput, update_meal() (+1 more)

### Community 52 - "food_detection_overlay.dart"
Cohesion: 0.08
Nodes (17): build, DateSelector, dayLabels, onSelected, selectedIndex, build, FoodDetectionOverlay, labels (+9 more)

### Community 53 - "build"
Cohesion: 0.10
Nodes (8): build, build, build, ImageEditorScreen, build, build, build, build

### Community 54 - "food_search_screen.dart"
Cohesion: 0.12
Nodes (14): build, _controller, createState, dispose, FoodSearchScreen, _FoodSearchScreenState, _initCatalog, initState (+6 more)

### Community 55 - "../../core/theme/app_spacing.dart"
Cohesion: 0.11
Nodes (14): LoginScreen, BeforeAfterScannerScreen, build, build, ConfirmationBottomSheet, confirmLabel, message, onConfirm (+6 more)

### Community 56 - "calculate_daily_totals"
Cohesion: 0.18
Nodes (9): answer_nutrition_question(), _week_summary(), calculate_daily_totals(), calculate_weekly_summary(), _avg_field(), to_local_date_str(), test_assistant_week_comparison_and_swap_simulation(), test_timezone_utc_plus_7_boundary_in_stats_and_assistant() (+1 more)

### Community 57 - "vietnamese_search.py"
Cohesion: 0.24
Nodes (6): _contains_at_word_start(), normalize_vi(), score_food_match(), search_foods(), main(), main()

### Community 58 - "Nutrition-API.md"
Cohesion: 0.13
Nodes (11): Meal, Recipe & Feedback API, Nutrition, Food Catalog & Barcode API, Statistics & System Health API, 6 bước triển khai, Phase 04 — Nutrition Database, 6 bước triển khai, Phase 09 — OCR & Barcode Scanner, 6 bước triển khai (+3 more)

### Community 59 - "CaloLens Web Administration Dashboard"
Cohesion: 0.50
Nodes (3): Authentication, CaloLens Web Administration Dashboard, Features

### Community 68 - "FoodRecognitionProvider"
Cohesion: 0.10
Nodes (4): ClarificationEngine, FoodRecognitionProvider, PortionEstimator, Interface thay thế Provider (`FoodRecognitionProvider`)

### Community 77 - "Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0"
Cohesion: 0.25
Nodes (7): 1. Thông tin cơ bản (Store Listing), 2. Full Description (tiếng Việt), 3. Release Notes (v1.5.0), 4. Assets đồ họa (đã tạo sẵn trong thư mục này), 5. Bảng khai báo Data Safety (khớp `/privacy`), 6. Checklist 6 bước nộp lên CH Play, Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0

### Community 78 - "test_ai_research.py"
Cohesion: 0.23
Nodes (7): box_iou(), calorie_range_metrics(), macro_f1(), mask_iou_and_dice(), regression_metrics(), top_k_accuracy(), test_ai_metrics_suite()

### Community 79 - "test_upgrades.py"
Cohesion: 0.27
Nodes (6): preprocess_meal_image(), _make_jpeg_bytes(), _make_sharp_jpeg(), _StubProvider, test_pillow_pixel_quality_and_preprocessing(), test_scan_stages_admin_endpoints_security_headers_and_web_admin()

### Community 80 - "SecurityHeadersMiddleware"
Cohesion: 0.18
Nodes (4): RequestIdMiddleware, SecurityHeadersMiddleware, Các nâng cấp đã thực hiện, Session 004 — Production & Research Upgrades

### Community 81 - "app_spacing.dart"
Cohesion: 0.13
Nodes (13): AppSpacing, bottomSheetRadius, buttonRadius, cardRadius, inputRadius, lg, md, minTouchTarget (+5 more)

### Community 82 - "services"
Cohesion: 0.13
Nodes (14): generateValue, key, sync, value, services, buildCommand, envVars, healthCheckPath (+6 more)

### Community 83 - "meal_card.dart"
Cohesion: 0.20
Nodes (9): build, caloriesKcal, itemCount, MealCard, mealTime, onDelete, onEdit, onTap (+1 more)

### Community 84 - "api_client.dart"
Cohesion: 0.12
Nodes (10): CaloLensApiClient, delete, _dio, patch, post, syncServiceProvider, token, _apiClient (+2 more)

### Community 85 - "nutrition_label_ocr_screen.dart"
Cohesion: 0.18
Nodes (11): build, createState, dispose, _error, _loading, NutritionLabelOcrScreen, _NutritionLabelOcrScreenState, _ocrInput (+3 more)

### Community 87 - "test_vietnamese_catalog_112.py"
Cohesion: 0.13
Nodes (20): audit_atwater_consistency(), compare_composite_vs_components(), enrich_analysis_with_nutrition(), _find_best_food(), _food_to_record(), resolve_counting_strategy(), _load_seed(), test_134_foods_schema_atwater_and_zero_collisions() (+12 more)

### Community 88 - "HuggingFaceLocalProvider"
Cohesion: 0.22
Nodes (3): HuggingFaceLocalProvider, Current Progress, Hạn chế môi trường còn tồn tại (báo cáo trung thực)

### Community 89 - "test_upgrades.py"
Cohesion: 0.18
Nodes (8): _analyze_pixels_with_pillow(), detect_image_format(), ImageQualityReport, inspect_image_quality(), _parse_jpeg_size(), _parse_png_size(), test_demo_sample_images_pass_pillow_pixel_qc(), test_image_quality_rejects_invalid_and_accepts_png_with_warning()

### Community 90 - "create_app"
Cohesion: 0.12
Nodes (14): create_app(), reset_store_for_tests(), _setup(), test_guest_migration_prevents_duplicates(), test_user_isolation_and_profile_lifecycle(), test_categories_endpoint_pagination_search_and_calculate_api(), _setup(), test_before_after_memory_consent_and_assistant_guardrails() (+6 more)

### Community 92 - "../../core/constants/app_colors.dart"
Cohesion: 0.06
Nodes (29): build, CameraCaptureButton, onPressed, size, build, ConfidenceIndicator, uncertainty, actionLabel (+21 more)

### Community 93 - "register_exception_handlers"
Cohesion: 0.33
Nodes (5): register_exception_handlers(), handle_app_error(), handle_unexpected_error(), ErrorDetail, ErrorResponse

### Community 94 - "AppError"
Cohesion: 0.09
Nodes (11): _build_recipe_record(), create_recipe(), delete_recipe(), list_recipes(), RecipeIngredientInput, RecipeRequest, update_recipe(), get_current_user() (+3 more)

### Community 95 - "Session 022 — CaloLens v1.6"
Cohesion: 0.40
Nodes (4): Giải thích trung thực: Vì sao APK chỉ `1.14 MB`?, Kiểm thử, Nâng cấp chính trong v1.6, Session 022 — CaloLens v1.6

### Community 96 - "AuthenticatedUser"
Cohesion: 0.10
Nodes (18): add_favorite(), add_water_log(), add_weight_log(), delete_favorite(), delete_water_log(), delete_weight_log(), FavoriteRequest, get_statistics_summary() (+10 more)

### Community 97 - "recipe_analyzer_screen.dart"
Cohesion: 0.15
Nodes (13): build, createState, dispose, _error, _foodId, _loading, _name, RecipeAnalyzerScreen (+5 more)

### Community 98 - "Hướng dẫn cài đặt các công cụ còn thiếu (Windows)"
Cohesion: 0.33
Nodes (6): 1. Flutter SDK (cần cho Phase 02+), 2. Supabase CLI (cần cho Phase 03+), 3. Docker Desktop (tùy chọn cho container local), 4. Obsidian Desktop (tùy chọn), Environment Setup & Verified Tool Audit, Hướng dẫn cài đặt các công cụ còn thiếu (Windows)

### Community 99 - "external_nutrition.py"
Cohesion: 0.18
Nodes (4): OpenFoodFactsClient, _opt_dec(), USDAFoodDataClient, test_usda_and_off_clients_with_mock_transport()

### Community 101 - "validate_manifest_records"
Cohesion: 0.15
Nodes (5): aggregate_seed_results(), format_markdown_table(), test_benchmark_runner_and_manifest_validator(), validate_manifest_file(), validate_manifest_records()

### Community 102 - "Current-Progress.md"
Cohesion: 0.09
Nodes (19): Development Dashboard, Trạng thái 12 Phases (72 bước), Next Actions, 6 bước triển khai, Bằng chứng kiểm thử, Phase 01 — Project Foundation & Knowledge Management, Unit & Integration Tests (Local Verified), Session 002 — Phases 02 to 12 Full Implementation (+11 more)

### Community 103 - "barcode_scanner_screen.dart"
Cohesion: 0.15
Nodes (13): apiClientProvider, _barcodeInput, BarcodeScannerScreen, _BarcodeScannerScreenState, createState, dispose, _error, _loading (+5 more)

### Community 104 - "test_pwa_android_release.py"
Cohesion: 0.28
Nodes (3): test_signed_android_apk_and_aab_structure(), test_twa_manifest_assetlinks_privacy_and_sw(), main()

### Community 105 - "Session 017 — CaloLens v1.1"
Cohesion: 0.40
Nodes (4): Hạn chế báo cáo trung thực, Kiểm thử, Nâng cấp chính (bổ sung vào tab `Thống kê` `#tab-stats`), Session 017 — CaloLens v1.1

### Community 106 - "Session 018 — CaloLens v1.2"
Cohesion: 0.40
Nodes (4): Hạn chế báo cáo trung thực, Kiểm thử, Nâng cấp chính, Session 018 — CaloLens v1.2

### Community 107 - "json"
Cohesion: 0.06
Nodes (12): _load_catalog(), _load_label_map(), _normalize_label(), run_benchmark(), test_build_analysis_honest_uncertainty_and_no_fake_calories(), test_hf_label_mapping_diacritics_and_food101(), test_provider_resolution_and_runtime_status_no_secret_leak(), build_ai_lab_payload() (+4 more)

### Community 108 - "logging.py"
Cohesion: 0.21
Nodes (3): configure_logging(), JsonFormatter, redact_sensitive()

### Community 109 - "HealthResponse"
Cohesion: 0.22
Nodes (5): health(), ready(), HealthResponse, PaginationMeta, ReadyResponse

### Community 110 - "ai_nutrition_assistant_screen.dart"
Cohesion: 0.20
Nodes (7): _ask, build, createState, dispose, _input, _loading, _prompts

### Community 112 - "Functional-Requirements.md"
Cohesion: 0.12
Nodes (14): Acceptance Criteria, 1. Xác thực & Hồ sơ (FR-AUTH), 2. Camera & Kiểm tra ảnh (FR-CAM), 3. Nhận diện, Khẩu phần & Làm rõ AI (FR-AI), 4. Dinh dưỡng, OCR, Barcode & Công thức (FR-NUT), 5. Nhật ký, Thống kê & Cá nhân hóa (FR-LOG), Functional Requirements, Non-Functional Requirements (+6 more)

### Community 113 - "Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB)"
Cohesion: 0.40
Nodes (4): Nâng cấp đã thực hiện, Phát hiện trung thực trước nâng cấp, Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB), Trạng thái biên dịch APK Flutter thật (báo cáo trung thực)

### Community 114 - "ConsumerState"
Cohesion: 0.32
Nodes (6): AiNutritionAssistantScreen, _AiNutritionAssistantScreenState, HomeDashboardScreen, _HomeDashboardScreenState, DailyFoodDiaryScreen, _DailyFoodDiaryScreenState

### Community 115 - "re"
Cohesion: 0.36
Nodes (3): test_every_table_in_initial_schema_enables_rls(), test_no_forbidden_secrets_and_flutter_structural_integrity(), main()

### Community 117 - "Session 005 — Multi-Dish Accuracy Upgrades & Calorie Discrepancy Test"
Cohesion: 0.50
Nodes (4): Các nâng cấp & sửa lỗi sai số, Kiểm thử & Xác minh, Kết quả chạy `scripts/run_food_demo.py` trên 4 ảnh mẫu, Session 005 — Multi-Dish Accuracy Upgrades & Calorie Discrepancy Test

### Community 118 - "food_detail_screen.dart"
Cohesion: 0.29
Nodes (5): build, FoodDetailScreen, foodName, sourceLabel, uncertainty

### Community 120 - "Screen-Inventory.md"
Cohesion: 0.11
Nodes (16): Chiến lược Offline Sync (Guest ↔ Cloud), Mobile Architecture (Flutter), Ngăn xếp công nghệ, Phân tầng Feature-First, Color Palette, Reusable UI Components, Screen Inventory (32 màn hình), Luồng chính: Chụp ảnh → Nhận diện → Làm rõ → Xác nhận → Lưu nhật ký (+8 more)

### Community 121 - "Food Detection"
Cohesion: 0.50
Nodes (4): Chỉ số đánh giá, Food Detection, Tình huống thách thức cần xử lý, Ứng viên mô hình thử nghiệm

### Community 122 - "Session 013 — CaloLens v7"
Cohesion: 0.50
Nodes (3): Ghi chú trung thực, Nâng cấp đã thực hiện, Session 013 — CaloLens v7

### Community 123 - "food_search_input.dart"
Cohesion: 0.29
Nodes (5): build, controller, FoodSearchInput, hintText, onChanged

### Community 124 - "Security-Policies.md"
Cohesion: 0.10
Nodes (17): CaloLens Database (Supabase PostgreSQL), Quy ước bắt buộc (bắt đầu triển khai từ Phase 03), Database Architecture (Supabase PostgreSQL + Drift/SQLite), Nguyên tắc thiết kế, Phân nhóm 28 bảng, Entity-Relationship Diagram (28 bảng), Migration History, Relationships & Indexing Strategy (+9 more)

### Community 125 - "ai_camera_scanner_screen.dart"
Cohesion: 0.13
Nodes (10): createState, _cycleFlash, _flashMode, _isFrontCamera, _modeIndex, _modes, _showCaptureTips, AiProcessingScreen (+2 more)

### Community 126 - "CaloLens — AI Nutrition & Food Scanner (v2.2.0)"
Cohesion: 0.25
Nodes (8): Benchmark thực tế (ONNX `q4` trên trình duyệt mobile, không bịa số liệu), CaloLens — AI Nutrition & Food Scanner (v2.6.0), Cấu trúc thư mục, Hai hướng phát triển song song, Quick Start (Backend & Verification), Quy tắc kiến trúc bất biến, Trải nghiệm trực tiếp & Bản phát hành, Tài liệu quan trọng

### Community 128 - "validate_barcode"
Cohesion: 0.25
Nodes (5): BarcodeValidation, _ean_checksum_ok(), validate_barcode(), test_barcode_validation_and_unknown_honest_404(), test_ocr_label_servings_and_half_package_and_warnings()

### Community 129 - "Vietnamese Food Dataset"
Cohesion: 0.50
Nodes (4): 16 nhóm món ăn ưu tiên, Nguồn dữ liệu dinh dưỡng tham chiếu, Quy tắc chống rò rỉ dữ liệu & quyền riêng tư, Vietnamese Food Dataset

### Community 130 - "Test-Plan.md"
Cohesion: 0.29
Nodes (4): Bug Tracker, Integration Tests, Các tầng kiểm thử, Test Plan

### Community 131 - "Phase-01.md"
Cohesion: 0.19
Nodes (9): Deployment Architecture, Kiểm soát chi phí AI & hạ tầng, Môi trường, Chạy backend local (không cần Docker), Chạy bằng Docker Compose (sau khi mở Docker Desktop), Deployment Guide, Nguyên tắc triển khai Production (Phase 12), Monitoring & Observability (+1 more)

### Community 132 - "main.dart"
Cohesion: 0.33
Nodes (3): build, CaloLensApp, main

### Community 133 - "Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)"
Cohesion: 0.29
Nodes (6): Kiểm thử & xác minh, Kết quả thực đo Depth Anything V2 Small (CPU, `ai/.venv`), Lưu ý trung thực, Mục tiêu phiên, Nâng cấp UI/API CaloLens v6, Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)

### Community 134 - "Session 020 — CaloLens v1.4"
Cohesion: 0.50
Nodes (3): Kiểm thử, Nâng cấp chính, Session 020 — CaloLens v1.4

### Community 135 - "Session 015 — CaloLens v9"
Cohesion: 0.50
Nodes (3): Kiểm thử, Nâng cấp chính, Session 015 — CaloLens v9

### Community 138 - "Session 019 — CaloLens v1.3 & Android APK / AAB"
Cohesion: 0.33
Nodes (5): Build & Phát hành Android APK + AAB THẬT, Hạn chế trung thực (CH Play), Kiểm thử, Session 019 — CaloLens v1.3 & Android APK / AAB, Tính năng mới trong CaloLens v1.3

### Community 139 - "Session 026 — CaloLens v2.1.0 (Phone Root-Cause Fixes & Real ONNX q4)"
Cohesion: 0.50
Nodes (3): Kết quả kiểm thử thực tế trên `https://calolens-v6.vercel.app`, Session 026 — CaloLens v2.1.0 (Phone Root-Cause Fixes & Real ONNX q4), Tóm tắt lỗi thực tế đã phát hiện & sửa triệt để

### Community 141 - "Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)"
Cohesion: 0.33
Nodes (5): 3 nguyên nhân gốc đã phát hiện khi kiểm tra điện thoại thật, 5 bản sửa tận gốc trong v2.0 (`https://calolens-v6.vercel.app`), Kiểm thử, Lưu ý trung thực về độ chính xác trên điện thoại, Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)

### Community 142 - "CaloLens Android APK & Google Play (CH Play) Guide"
Cohesion: 0.40
Nodes (4): 1. Tải APK cài thử trực tiếp (miễn phí), 2. Đăng lên Google Play (CH Play), 3. Build APK Flutter thuần (`apps/mobile/`), CaloLens Android APK & Google Play (CH Play) Guide

### Community 143 - "CaloLens — AI Nutrition & Food Scanner"
Cohesion: 0.67
Nodes (3): Bản đồ điều hướng Vault, CaloLens — AI Nutrition & Food Scanner, Mục tiêu cốt lõi

### Community 145 - "Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ"
Cohesion: 0.40
Nodes (4): Kết quả tự kiểm thử toàn diện, Nâng cấp & Hoàn thiện gói CH Play, Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ, Trung thực về APK/AAB & CH Play

### Community 146 - "Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật"
Cohesion: 0.40
Nodes (4): 7 lỗi nghiêm trọng đã phát hiện và sửa triệt để, Cải tiến build APK Android, Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật, Xác nhận trung thực

### Community 147 - "v1/auth.py"
Cohesion: 0.17
Nodes (7): delete_account(), export_account_data(), get_current_profile(), GuestMigrationRequest, migrate_guest_meals(), ProfileUpdateRequest, update_current_profile()

### Community 151 - "Food Classification"
Cohesion: 0.67
Nodes (3): Chỉ số đánh giá, Food Classification, Hướng thử nghiệm

### Community 152 - "Session 014 — CaloLens v8"
Cohesion: 0.21
Nodes (6): Kiểm thử, Nâng cấp đã triển khai & xác minh live, Session 014 — CaloLens v8, Kiểm thử, Nâng cấp chính (mốc v1.0 — phủ đầy đủ các chế độ cốt lõi Master Prompt 5.2), Session 016 — CaloLens v1.0

### Community 153 - "Session 027 — CaloLens v2.2.0"
Cohesion: 0.50
Nodes (3): Kiểm thử & Triển khai, Nâng cấp đã triển khai, Session 027 — CaloLens v2.2.0

### Community 154 - "Model Evaluation Protocol"
Cohesion: 0.67
Nodes (3): Giao thức tái lập, Model Evaluation Protocol, Nhóm chỉ số đánh giá tách biệt

### Community 155 - "Current Status & Limitations (2026-12-30 — CaloLens v2.5.0)"
Cohesion: 0.40
Nodes (4): Current Status & Limitations (2026-12-30 — CaloLens v2.5.0), Live Production & GitHub, v2.5.0 Upgrades, Verified Checks (2026-12-30)

### Community 157 - "Session 001 — Phase 01 Foundation"
Cohesion: 0.50
Nodes (4): Bước tiếp theo, Kiểm thử & Xác minh thực tế, Session 001 — Phase 01 Foundation, Trạng thái công cụ

### Community 158 - "Session 028 — CaloLens v2.3.0"
Cohesion: 0.50
Nodes (3): Kết quả xác minh, Nâng cấp chuyên sâu đã triển khai, Session 028 — CaloLens v2.3.0

### Community 159 - "Food Segmentation"
Cohesion: 0.67
Nodes (3): Chỉ số đánh giá, Food Segmentation, Hướng tiếp cận

## Knowledge Gaps
- **313 isolated node(s):** `_barcodeInput`, `createState`, `dispose`, `_error`, `_loading` (+308 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1157 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SQLiteStore` connect `SQLiteStore` to `food.py`, `AuthenticatedUser`, `sqlite_store.py`, `Current-Progress.md`, `v1/nutrition.py`, `confirm_scan`, `verify_food`, `SecurityHeadersMiddleware`, `v1/auth.py`, `meals.py`, `test_vietnamese_catalog_112.py`, `create_app`, `delete_scan`, `AppError`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 51 inferred relationships involving `SQLiteStore` (e.g. with `admin_list_audit_logs()` and `admin_list_feedback()`) actually correct?**
  _`SQLiteStore` has 51 INFERRED edges - model-reasoned connections that need verification._
- **What connects `_barcodeInput`, `createState`, `dispose` to the rest of the system?**
  _313 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `food.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0915915915915916 - nodes in this community are weakly interconnected._
- **Why does `FoodRecognitionProvider` connect `FoodRecognitionProvider` to `hybrid_router.py`, `FoodItemPrediction`, `ImagePayload`, `Current-Progress.md`, `confirm_scan`, `AI Pipeline & Nutrition Rules`, `Model-Evaluation.md`, `HuggingFaceInferenceProvider`, `test_scans_portion_clarify.py`, `test_upgrades.py`, `test_vlm_pipeline_upgrade.py`, `HuggingFaceLocalProvider`, `create_app`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `FoodAnalysisResponse` (e.g. with `HuggingFaceInferenceProvider` and `HuggingFaceLocalProvider`) actually correct?**
  _`FoodAnalysisResponse` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `SQLiteStore` be split into smaller, more focused modules?**
  _Cohesion score 0.11463046757164404 - nodes in this community are weakly interconnected._