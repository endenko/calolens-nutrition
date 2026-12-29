# Graph Report - Project(2)Stillinthinking  (2026-12-29)

## Corpus Check
- 305 files · ~208,044 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 56 file(s) not represented in the graph (top: (none) 54, .aab 1, .apk 1)

## Summary
- 2308 nodes · 4758 edges · 147 communities (118 shown, 29 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 278 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- SQLiteStore
- backend
- app_colors.dart
- dependencies
- Nutrition-API.md
- nutrition_preferences_screen.dart
- project.yml
- nutrition_calculator.py
- steps
- metrics
- AppError
- AI Pipeline & Nutrition Rules
- with
- home_dashboard_screen.dart
- test_audit_fixes.py
- colorize_depth
- test_health.py
- re
- AGENTS.md — CaloLens Development Agent Operating Guide
- rules
- FoodAnalysisResponse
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
- app_theme.dart
- RateLimitMiddleware
- hybrid_router.py
- FoodItemPrediction
- interfaces.py
- data_export_account_screen.dart
- AuthenticatedUser
- CaloLens Datasets
- Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit
- food_item_card.dart
- feedback.py
- app.js
- recipes.py
- Model-Evaluation.md
- package:flutter/material.dart
- ai_clarification_screen.dart
- test_scans_portion_clarify.py
- local_database.dart
- app_router.dart
- update_meal
- food_detection_overlay.dart
- build
- food_search_screen.dart
- create_app
- pathlib
- register_exception_handlers
- CaloLens Web Administration Dashboard
- infrastructure/README.md
- api_contracts_and_testing.md
- architecture_and_database.md
- ClarificationEngine
- project_overview.md
- tech_stack_and_conventions.md
- calolens-backend
- Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0
- test_ai_research.py
- _RecordingMultiAngleProvider
- api_client.dart
- app_spacing.dart
- services
- build_vercel.py
- api_client.dart
- nutrition_label_ocr_screen.dart
- holdout_accuracy_test.py
- test_vlm_pipeline_upgrade.py
- get_daily_nutrition
- image_quality.py
- run_food_demo.py
- run_experiment.py
- ../../core/constants/app_colors.dart
- _draw_logo
- privacy_settings_screen.dart
- Session 022 — CaloLens v1.6
- AuthenticatedUser
- recipe_analyzer_screen.dart
- create_custom_food
- external_nutrition.py
- SegmentationModel
- CaloLens — AI Nutrition & Food Scanner
- Current-Progress.md
- barcode_scanner_screen.dart
- Session 013 — CaloLens v7
- test_meals_stats_personalization.py
- Food Classification
- Unit-Tests.md
- logging.py
- food_item_card.dart
- ai_nutrition_assistant_screen.dart
- Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)
- Functional-Requirements.md
- hf_food_classifier.py
- ConsumerState
- confirmation_bottom_sheet.dart
- splitter.py
- Model Evaluation Protocol
- build_worker.py
- Screen-Inventory.md
- Food Detection
- build_worker.py
- food_search_input.dart
- Security-Policies.md
- portion_selector.dart
- CaloLens — AI Nutrition & Food Scanner
- validate_barcode
- Vietnamese Food Dataset
- Phase-01.md
- main.dart
- Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)
- Session 019 — CaloLens v1.3 & Android APK / AAB
- DepthSummary
- Session 017 — CaloLens v1.1
- DetectedFoodInstance
- generate_feature_graphic.py
- CaloLens Android APK & Google Play (CH Play) Guide
- Session 018 — CaloLens v1.2
- Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB)
- Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ
- Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật
- v1/auth.py
- Food Segmentation
- Session 014 — CaloLens v8
- reset_store_for_tests
- ._seed_foods_if_empty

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
- `Session 002 — Phases 02 to 12 Full Implementation` --references--> `SQLiteStore`  [INFERRED]
  docs/CaloLens-Vault/10-Session-Logs/Session-002-Phases-02-to-12.md → backend/app/repositories/sqlite_store.py
- `Hướng tiếp cận` --references--> `DetectedFoodInstance`  [INFERRED]
  docs/CaloLens-Vault/03-AI-Research/Food-Segmentation.md → ai/inference/interfaces.py
- `Food Analysis & OCR API` --references--> `FoodAnalysisResponse`  [INFERRED]
  docs/CaloLens-Vault/05-API/Food-Analysis-API.md → backend/app/schemas/analysis.py
- `Kiểm soát chi phí AI & hạ tầng` --references--> `Settings`  [INFERRED]
  docs/CaloLens-Vault/02-Architecture/Deployment-Architecture.md → backend/app/core/config.py
- `ADR-002: Hybrid AI Pipeline & Provider Abstraction` --references--> `FoodRecognitionProvider`  [INFERRED]
  docs/CaloLens-Vault/09-Decisions/ADR-002-AI-Pipeline.md → backend/app/services/ai_provider.py

## Import Cycles
- None detected.

## Communities (147 total, 29 thin omitted)

### Community 0 - "typing"
Cohesion: 0.09
Nodes (9): ModelVersionRequest, require_admin(), VerifyFoodRequest, list_recipes(), get_current_user(), _verify_supabase_token(), get_settings(), get_store() (+1 more)

### Community 1 - "SQLiteStore"
Cohesion: 0.09
Nodes (18): admin_list_audit_logs(), admin_list_feedback(), admin_list_model_versions(), admin_overview(), admin_register_model_version(), verify_food(), get_food(), get_food_nutrition() (+10 more)

### Community 2 - "backend"
Cohesion: 0.05
Nodes (39): build, container_name, env_file, environment, healthcheck, ports, restart, volumes (+31 more)

### Community 3 - "app_colors.dart"
Cohesion: 0.11
Nodes (17): accentOrange, accentYellow, AppColors, backgroundCream, carbs, cardWhite, darkBackground, deepForest (+9 more)

### Community 4 - "dependencies"
Cohesion: 0.07
Nodes (28): dependencies, camera, dio, drift, fl_chart, flutter, flutter_riverpod, go_router (+20 more)

### Community 5 - "Nutrition-API.md"
Cohesion: 0.17
Nodes (7): Meal, Recipe & Feedback API, Nutrition, Food Catalog & Barcode API, Statistics & System Health API, 6 bước triển khai, Phase 09 — OCR & Barcode Scanner, 6 bước triển khai, Phase 11 — Personalization & Advanced AI

### Community 6 - "nutrition_preferences_screen.dart"
Cohesion: 0.10
Nodes (11): build, build, build, build, createState, _neutralDiaryMode, NutritionPreferencesScreen, _NutritionPreferencesScreenState (+3 more)

### Community 7 - "project.yml"
Cohesion: 0.08
Nodes (25): activation_command, activation_command_timeout, added_modes, agent_interface, default_modes, encoding, excluded_apis, excluded_tools (+17 more)

### Community 8 - "nutrition_calculator.py"
Cohesion: 0.09
Nodes (30): _calculate_items(), FoodNutritionRecord, NutrientProfile, NutritionCalculationResult, ServingConversion, calculate_consumed_portion(), calculate_daily_totals(), calculate_estimation_range() (+22 more)

### Community 9 - "steps"
Cohesion: 0.09
Nodes (24): name, runs-on, steps, run, jobs, backend, mobile, defaults (+16 more)

### Community 10 - "metrics"
Cohesion: 0.09
Nodes (21): experiments, goal, id, method, status, metrics, calories, detection (+13 more)

### Community 11 - "AppError"
Cohesion: 0.09
Nodes (20): before_after_scan(), BeforeAfterRequest, clarify_scan(), ClarifyScanRequest, confirm_scan(), ConfirmScanRequest, delete_scan(), get_scan() (+12 more)

### Community 12 - "AI Pipeline & Nutrition Rules"
Cohesion: 0.24
Nodes (5): HybridInferenceResult, PortionEstimate, VLMFoodHypothesis, fuse_hybrid_outputs(), AI Pipeline & Nutrition Rules

### Community 13 - "with"
Cohesion: 0.07
Nodes (29): default, description, type, defaults, runs-on, steps, run, build_aab (+21 more)

### Community 14 - "home_dashboard_screen.dart"
Cohesion: 0.07
Nodes (23): _asDouble, _calories, _carbs, createState, _error, _fat, _fiber, initState (+15 more)

### Community 15 - "test_audit_fixes.py"
Cohesion: 0.12
Nodes (12): answer_nutrition_question(), _week_summary(), to_local_date_str(), _StubProvider, test_assistant_week_comparison_and_swap_simulation(), test_pagination_delete_endpoints_multi_angle_and_items_override(), test_rate_limit_middleware_enforces_429_and_exempts_health(), test_timezone_utc_plus_7_boundary_in_stats_and_assistant() (+4 more)

### Community 16 - "colorize_depth"
Cohesion: 0.24
Nodes (6): colorize_depth(), compute_region_proxies(), load_dino_boxes(), main(), colorize_depth(), main()

### Community 17 - "test_health.py"
Cohesion: 0.36
Nodes (6): _client(), test_health_endpoint_returns_ok_and_request_id(), test_health_propagates_incoming_request_id(), test_openapi_schema_exposes_all_versioned_routes(), test_protected_endpoint_requires_auth(), test_ready_reports_honest_configuration_status()

### Community 18 - "re"
Cohesion: 0.07
Nodes (19): _extract_json_loose(), main(), run_food101_vit(), run_grounding_dino(), run_smolvlm2_food_extract(), _extract_decimal(), parse_nutrition_label_text(), test_ocr_label_servings_and_half_package_and_warnings() (+11 more)

### Community 19 - "AGENTS.md — CaloLens Development Agent Operating Guide"
Cohesion: 0.25
Nodes (7): 1. Session Startup Checklist, 2. Three-Tool Development Workflow, 3. Hard Architectural Invariants, 4. 30 Mandatory Development Rules, 5. Verification Commands (Windows PowerShell 5.1), 6. Phase Completion Report Template, AGENTS.md — CaloLens Development Agent Operating Guide

### Community 20 - "rules"
Cohesion: 0.29
Nodes (6): include, linter, rules, avoid_print, prefer_const_constructors, prefer_final_locals

### Community 21 - "FoodAnalysisResponse"
Cohesion: 0.06
Nodes (16): FoodAnalysisResponse, ImagePayload, GeminiVisionProvider, _map_http_error(), OpenAIVisionProvider, _sanitize_vlm_payload(), UnconfiguredFoodRecognitionProvider, test_food_analysis_response_accepts_section_8_2_example() (+8 more)

### Community 22 - "onboarding_screen.dart"
Cohesion: 0.10
Nodes (18): chips, _controller, createState, description, dispose, icon, OnboardingScreen, _OnboardingScreenState (+10 more)

### Community 23 - "barcode_lookup.py"
Cohesion: 0.21
Nodes (7): is_valid_gs1_barcode(), lookup_open_food_facts(), _opt_float(), parse_off_product(), test_gs1_barcode_validation(), test_parse_off_product_preserves_missing_as_none_and_converts_salt(), test_parse_off_product_returns_none_when_not_found()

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

### Community 32 - "app_theme.dart"
Cohesion: 0.18
Nodes (4): AppTheme, AppTypography, buildTextTheme, numeric

### Community 33 - "RateLimitMiddleware"
Cohesion: 0.11
Nodes (10): RateLimitMiddleware, RequestIdMiddleware, SecurityHeadersMiddleware, 6 bước triển khai, Phase 12 — Testing, Optimization & Deployment, Kiểm thử & Xác minh, Lỗi phát hiện & đã sửa, Session 003 — Full Audit, Bug Fixes & Verification (+2 more)

### Community 34 - "hybrid_router.py"
Cohesion: 0.07
Nodes (16): build_analysis_from_hf_predictions(), HuggingFaceLocalProvider, map_hf_label_to_catalog(), normalize_hf_label(), fuse_multi_model_predictions(), HybridFusionDecision, map_english_object_to_vn(), test_build_analysis_honest_uncertainty_and_no_fake_calories() (+8 more)

### Community 35 - "FoodItemPrediction"
Cohesion: 0.09
Nodes (31): ClarificationQuestion, FoodItemPrediction, apply_clarification_answers(), _parse_custom_number(), RuleBasedClarificationEngine, compare_composite_vs_components(), enrich_analysis_with_nutrition(), _find_best_food() (+23 more)

### Community 36 - "interfaces.py"
Cohesion: 0.16
Nodes (4): YOLOSegmentationAdapter, BoundingBox, DetectedFoodInstance, attach_mask_ref()

### Community 37 - "data_export_account_screen.dart"
Cohesion: 0.16
Nodes (10): accessTokenProvider, build, createState, DataExportAccountScreen, _DataExportAccountScreenState, _deleteAccount, _error, _exportData (+2 more)

### Community 38 - "AuthenticatedUser"
Cohesion: 0.15
Nodes (4): create_scan(), _prepare_vlm_payload(), FoodRecognitionProvider, Interface thay thế Provider (`FoodRecognitionProvider`)

### Community 40 - "Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit"
Cohesion: 0.40
Nodes (5): Kết quả thực đo 4 dòng AI (đều `apache-2.0`, chạy thật trên CPU `torch 2.16.0+cpu`, `transformers 5.27.1`), Lỗi giao diện & dữ liệu phát hiện qua chụp màn hình Edge thật (đã sửa 5/5), Mục tiêu, Session 011 — Multi-Model AI Lab v5, Hybrid Router & Visual Screenshot Audit, Xác minh

### Community 41 - "food_item_card.dart"
Cohesion: 0.07
Nodes (23): build, createState, _totalMl, build, CalorieProgressRing, consumedKcal, neutralMode, size (+15 more)

### Community 42 - "feedback.py"
Cohesion: 0.17
Nodes (8): AssistantQueryRequest, CorrectionRequest, FeedbackRequest, get_memory_suggestions(), query_assistant(), submit_correction(), submit_feedback(), build_personal_suggestions()

### Community 43 - "app.js"
Cohesion: 0.64
Nodes (9): adminHeaders(), fetchJson(), loadAudit(), loadFeedback(), loadFoods(), loadModels(), loadOverviewAndHealth(), refreshAll() (+1 more)

### Community 44 - "recipes.py"
Cohesion: 0.33
Nodes (5): _build_recipe_record(), create_recipe(), RecipeIngredientInput, RecipeRequest, update_recipe()

### Community 45 - "Model-Evaluation.md"
Cohesion: 0.12
Nodes (15): AI Architecture (Hybrid Computer Vision + Multimodal AI), Chiến lược MVP vs Nghiên cứu, Pipeline suy luận tổng thể, Experiment Results, Nutrition Matching, Quy tắc khớp bắt buộc, Nguyên tắc trung thực, Portion Estimation (+7 more)

### Community 46 - "package:flutter/material.dart"
Cohesion: 0.05
Nodes (37): LoginScreen, build, RegisterScreen, build, GallerySelectionScreen, ImageEditorScreen, build, FavoriteFoodsScreen (+29 more)

### Community 47 - "ai_clarification_screen.dart"
Cohesion: 0.06
Nodes (29): AiCameraScannerScreen, _AiCameraScannerScreenState, createState, _cycleFlash, _flashMode, _isFrontCamera, _modeIndex, _modes (+21 more)

### Community 48 - "test_scans_portion_clarify.py"
Cohesion: 0.20
Nodes (9): estimate_by_reference_object(), estimate_by_segmentation_area(), estimate_by_serving_prior(), estimate_multi_angle(), estimate_user_assisted(), estimate_with_monocular_depth(), PortionEstimateResult, test_portion_estimator_priors_cover_common_vn_dishes_and_fruits() (+1 more)

### Community 49 - "local_database.dart"
Cohesion: 0.06
Nodes (29): amountMl, attempts, consumedAt, createdAt, edibleWeightG, entityId, entityType, foodId (+21 more)

### Community 51 - "update_meal"
Cohesion: 0.16
Nodes (9): _compute_totals_from_items(), create_meal(), CreateMealRequest, delete_meal(), get_meal(), list_meals(), MealItemInput, update_meal() (+1 more)

### Community 52 - "food_detection_overlay.dart"
Cohesion: 0.08
Nodes (17): build, DateSelector, dayLabels, onSelected, selectedIndex, build, FoodDetectionOverlay, labels (+9 more)

### Community 53 - "build"
Cohesion: 0.10
Nodes (8): build, build, build, build, build, build, build, build

### Community 54 - "food_search_screen.dart"
Cohesion: 0.12
Nodes (14): build, _controller, createState, dispose, FoodSearchScreen, _FoodSearchScreenState, _initCatalog, initState (+6 more)

### Community 56 - "create_app"
Cohesion: 0.15
Nodes (6): create_app(), health(), ready(), HealthResponse, PaginationMeta, ReadyResponse

### Community 57 - "pathlib"
Cohesion: 0.12
Nodes (5): _contains_at_word_start(), score_food_match(), search_foods(), main(), main()

### Community 58 - "register_exception_handlers"
Cohesion: 0.33
Nodes (5): register_exception_handlers(), handle_app_error(), handle_unexpected_error(), ErrorDetail, ErrorResponse

### Community 59 - "CaloLens Web Administration Dashboard"
Cohesion: 0.50
Nodes (3): Authentication, CaloLens Web Administration Dashboard, Features

### Community 77 - "Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0"
Cohesion: 0.25
Nodes (7): 1. Thông tin cơ bản (Store Listing), 2. Full Description (tiếng Việt), 3. Release Notes (v1.5.0), 4. Assets đồ họa (đã tạo sẵn trong thư mục này), 5. Bảng khai báo Data Safety (khớp `/privacy`), 6. Checklist 6 bước nộp lên CH Play, Hồ sơ Đăng tải Google Play Console (CH Play) — CaloLens v1.5.0

### Community 78 - "test_ai_research.py"
Cohesion: 0.21
Nodes (7): box_iou(), calorie_range_metrics(), macro_f1(), mask_iou_and_dice(), regression_metrics(), top_k_accuracy(), test_ai_metrics_suite()

### Community 79 - "_RecordingMultiAngleProvider"
Cohesion: 0.28
Nodes (3): _make_large_jpeg(), _RecordingMultiAngleProvider, test_create_scan_preprocesses_forwards_multi_angle_and_exposes_model_status()

### Community 80 - "api_client.dart"
Cohesion: 0.25
Nodes (4): delete, _dio, patch, post

### Community 81 - "app_spacing.dart"
Cohesion: 0.13
Nodes (13): AppSpacing, bottomSheetRadius, buttonRadius, cardRadius, inputRadius, lg, md, minTouchTarget (+5 more)

### Community 82 - "services"
Cohesion: 0.13
Nodes (14): generateValue, key, sync, value, services, buildCommand, envVars, healthCheckPath (+6 more)

### Community 83 - "build_vercel.py"
Cohesion: 0.43
Nodes (3): build_ai_lab_payload(), _dec_map(), main()

### Community 84 - "api_client.dart"
Cohesion: 0.15
Nodes (7): CaloLensApiClient, syncServiceProvider, token, _apiClient, migrateGuestMeals, SyncService, main

### Community 85 - "nutrition_label_ocr_screen.dart"
Cohesion: 0.18
Nodes (11): build, createState, dispose, _error, _loading, NutritionLabelOcrScreen, _NutritionLabelOcrScreenState, _ocrInput (+3 more)

### Community 86 - "holdout_accuracy_test.py"
Cohesion: 0.16
Nodes (3): main(), compute_pixel_qc(), main()

### Community 87 - "test_vlm_pipeline_upgrade.py"
Cohesion: 0.07
Nodes (20): get_models_status(), _resolve_provider(), Settings, HuggingFaceInferenceProvider, audit_atwater_consistency(), discover_local_model_weights(), _extract_json_block(), get_gemini_model_warning() (+12 more)

### Community 88 - "get_daily_nutrition"
Cohesion: 0.26
Nodes (7): calculate_nutrition(), CalculateItemRequest, CalculateMealRequest, get_daily_nutrition(), get_monthly_nutrition(), get_weekly_nutrition(), recalculate_nutrition()

### Community 89 - "image_quality.py"
Cohesion: 0.07
Nodes (20): aggregate_seed_results(), format_markdown_table(), generate_daily_insights(), _analyze_pixels_with_pillow(), detect_image_format(), ImageQualityReport, inspect_image_quality(), _parse_jpeg_size() (+12 more)

### Community 91 - "run_experiment.py"
Cohesion: 0.25
Nodes (3): dry_run_summary(), load_experiments_config(), validate_manifest_file()

### Community 92 - "../../core/constants/app_colors.dart"
Cohesion: 0.07
Nodes (24): build, CameraCaptureButton, onPressed, size, build, ConfidenceIndicator, uncertainty, build (+16 more)

### Community 93 - "_draw_logo"
Cohesion: 0.43
Nodes (5): _draw_logo(), quad(), tx(), ty(), main()

### Community 94 - "privacy_settings_screen.dart"
Cohesion: 0.33
Nodes (6): build, createState, _modelTrainingConsent, _personalMemory, PrivacySettingsScreen, _PrivacySettingsScreenState

### Community 95 - "Session 022 — CaloLens v1.6"
Cohesion: 0.40
Nodes (4): Giải thích trung thực: Vì sao APK chỉ `1.14 MB`?, Kiểm thử, Nâng cấp chính trong v1.6, Session 022 — CaloLens v1.6

### Community 96 - "AuthenticatedUser"
Cohesion: 0.14
Nodes (16): add_favorite(), add_water_log(), add_weight_log(), delete_favorite(), delete_water_log(), delete_weight_log(), FavoriteRequest, get_statistics_summary() (+8 more)

### Community 97 - "recipe_analyzer_screen.dart"
Cohesion: 0.15
Nodes (13): build, createState, dispose, _error, _foodId, _loading, _name, RecipeAnalyzerScreen (+5 more)

### Community 99 - "external_nutrition.py"
Cohesion: 0.18
Nodes (4): OpenFoodFactsClient, _opt_dec(), USDAFoodDataClient, test_usda_and_off_clients_with_mock_transport()

### Community 101 - "CaloLens — AI Nutrition & Food Scanner"
Cohesion: 0.67
Nodes (3): Bản đồ điều hướng Vault, CaloLens — AI Nutrition & Food Scanner, Mục tiêu cốt lõi

### Community 102 - "Current-Progress.md"
Cohesion: 0.07
Nodes (23): Development Dashboard, Trạng thái 12 Phases (72 bước), Next Actions, Bước tiếp theo, Kiểm thử & Xác minh thực tế, Session 001 — Phase 01 Foundation, Trạng thái công cụ, Session 002 — Phases 02 to 12 Full Implementation (+15 more)

### Community 103 - "barcode_scanner_screen.dart"
Cohesion: 0.15
Nodes (13): apiClientProvider, _barcodeInput, BarcodeScannerScreen, _BarcodeScannerScreenState, createState, dispose, _error, _loading (+5 more)

### Community 104 - "Session 013 — CaloLens v7"
Cohesion: 0.50
Nodes (3): Ghi chú trung thực, Nâng cấp đã thực hiện, Session 013 — CaloLens v7

### Community 105 - "test_meals_stats_personalization.py"
Cohesion: 0.47
Nodes (3): _setup(), test_before_after_memory_consent_and_assistant_guardrails(), test_meals_water_favorites_recipes_and_stats()

### Community 106 - "Food Classification"
Cohesion: 0.67
Nodes (3): Chỉ số đánh giá, Food Classification, Hướng thử nghiệm

### Community 107 - "Unit-Tests.md"
Cohesion: 0.12
Nodes (12): Bug Tracker, Integration Tests, Các tầng kiểm thử, Test Plan, Unit & Integration Tests (Local Verified), Các nâng cấp & sửa lỗi sai số, Kiểm thử & Xác minh, Kết quả chạy `scripts/run_food_demo.py` trên 4 ảnh mẫu (+4 more)

### Community 108 - "logging.py"
Cohesion: 0.21
Nodes (3): configure_logging(), JsonFormatter, redact_sensitive()

### Community 109 - "food_item_card.dart"
Cohesion: 0.18
Nodes (9): build, caloriesKcal, FoodItemCard, name, onDelete, onEdit, sourceLabel, uncertainty (+1 more)

### Community 110 - "ai_nutrition_assistant_screen.dart"
Cohesion: 0.20
Nodes (7): _ask, build, createState, dispose, _input, _loading, _prompts

### Community 111 - "Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)"
Cohesion: 0.33
Nodes (5): 3 nguyên nhân gốc đã phát hiện khi kiểm tra điện thoại thật, 5 bản sửa tận gốc trong v2.0 (`https://calolens-v6.vercel.app`), Kiểm thử, Lưu ý trung thực về độ chính xác trên điện thoại, Session 025 — CaloLens v2.0 (Sửa tận gốc lỗi dùng trên điện thoại & quét thật)

### Community 112 - "Functional-Requirements.md"
Cohesion: 0.12
Nodes (14): Acceptance Criteria, 1. Xác thực & Hồ sơ (FR-AUTH), 2. Camera & Kiểm tra ảnh (FR-CAM), 3. Nhận diện, Khẩu phần & Làm rõ AI (FR-AI), 4. Dinh dưỡng, OCR, Barcode & Công thức (FR-NUT), 5. Nhật ký, Thống kê & Cá nhân hóa (FR-LOG), Functional Requirements, Non-Functional Requirements (+6 more)

### Community 113 - "hf_food_classifier.py"
Cohesion: 0.33
Nodes (4): _load_catalog(), _load_label_map(), _normalize_label(), run_benchmark()

### Community 114 - "ConsumerState"
Cohesion: 0.32
Nodes (6): AiNutritionAssistantScreen, _AiNutritionAssistantScreenState, HomeDashboardScreen, _HomeDashboardScreenState, DailyFoodDiaryScreen, _DailyFoodDiaryScreenState

### Community 115 - "confirmation_bottom_sheet.dart"
Cohesion: 0.25
Nodes (7): build, ConfirmationBottomSheet, confirmLabel, message, onConfirm, show, title

### Community 117 - "Model Evaluation Protocol"
Cohesion: 0.67
Nodes (3): Giao thức tái lập, Model Evaluation Protocol, Nhóm chỉ số đánh giá tách biệt

### Community 120 - "Screen-Inventory.md"
Cohesion: 0.11
Nodes (16): Chiến lược Offline Sync (Guest ↔ Cloud), Mobile Architecture (Flutter), Ngăn xếp công nghệ, Phân tầng Feature-First, Color Palette, Reusable UI Components, Screen Inventory (32 màn hình), Luồng chính: Chụp ảnh → Nhận diện → Làm rõ → Xác nhận → Lưu nhật ký (+8 more)

### Community 121 - "Food Detection"
Cohesion: 0.50
Nodes (4): Chỉ số đánh giá, Food Detection, Tình huống thách thức cần xử lý, Ứng viên mô hình thử nghiệm

### Community 123 - "food_search_input.dart"
Cohesion: 0.29
Nodes (5): build, controller, FoodSearchInput, hintText, onChanged

### Community 124 - "Security-Policies.md"
Cohesion: 0.10
Nodes (17): CaloLens Database (Supabase PostgreSQL), Quy ước bắt buộc (bắt đầu triển khai từ Phase 03), Database Architecture (Supabase PostgreSQL + Drift/SQLite), Nguyên tắc thiết kế, Phân nhóm 28 bảng, Entity-Relationship Diagram (28 bảng), Migration History, Relationships & Indexing Strategy (+9 more)

### Community 125 - "portion_selector.dart"
Cohesion: 0.20
Nodes (7): AiProcessingScreen, _stages, build, onChanged, PortionSelector, _presets, weightG

### Community 126 - "CaloLens — AI Nutrition & Food Scanner"
Cohesion: 0.33
Nodes (6): CaloLens — AI Nutrition & Food Scanner, Cấu trúc thư mục, Hai hướng phát triển song song, Quick Start (Backend), Toolchain phát triển & trạng thái môi trường, Tài liệu quan trọng

### Community 128 - "validate_barcode"
Cohesion: 0.29
Nodes (4): BarcodeValidation, _ean_checksum_ok(), validate_barcode(), test_barcode_validation_and_unknown_honest_404()

### Community 129 - "Vietnamese Food Dataset"
Cohesion: 0.50
Nodes (4): 16 nhóm món ăn ưu tiên, Nguồn dữ liệu dinh dưỡng tham chiếu, Quy tắc chống rò rỉ dữ liệu & quyền riêng tư, Vietnamese Food Dataset

### Community 131 - "Phase-01.md"
Cohesion: 0.08
Nodes (22): Deployment Architecture, Kiểm soát chi phí AI & hạ tầng, Môi trường, Các luồng kiến trúc cốt lõi, System Architecture, Sơ đồ tổng thể, 6 bước triển khai, Bằng chứng kiểm thử (+14 more)

### Community 132 - "main.dart"
Cohesion: 0.33
Nodes (3): build, CaloLensApp, main

### Community 133 - "Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)"
Cohesion: 0.29
Nodes (6): Kiểm thử & xác minh, Kết quả thực đo Depth Anything V2 Small (CPU, `ai/.venv`), Lưu ý trung thực, Mục tiêu phiên, Nâng cấp UI/API CaloLens v6, Session 012 — CaloLens v6 (Depth Anything V2 + Vercel Live WebP + Real Photo Upload E2E)

### Community 135 - "Session 019 — CaloLens v1.3 & Android APK / AAB"
Cohesion: 0.33
Nodes (5): Build & Phát hành Android APK + AAB THẬT, Hạn chế trung thực (CH Play), Kiểm thử, Session 019 — CaloLens v1.3 & Android APK / AAB, Tính năng mới trong CaloLens v1.3

### Community 136 - "DepthSummary"
Cohesion: 0.19
Nodes (6): summarize_depth_region(), DepthSummary, estimate_volume_from_mask_depth(), test_depth_volume_hybrid_and_experiments_config(), Depth Estimation, Ràng buộc khoa học

### Community 139 - "Session 017 — CaloLens v1.1"
Cohesion: 0.40
Nodes (4): Hạn chế báo cáo trung thực, Kiểm thử, Nâng cấp chính (bổ sung vào tab `Thống kê` `#tab-stats`), Session 017 — CaloLens v1.1

### Community 142 - "CaloLens Android APK & Google Play (CH Play) Guide"
Cohesion: 0.40
Nodes (4): 1. Tải APK cài thử trực tiếp (miễn phí), 2. Đăng lên Google Play (CH Play), 3. Build APK Flutter thuần (`apps/mobile/`), CaloLens Android APK & Google Play (CH Play) Guide

### Community 143 - "Session 018 — CaloLens v1.2"
Cohesion: 0.40
Nodes (4): Hạn chế báo cáo trung thực, Kiểm thử, Nâng cấp chính, Session 018 — CaloLens v1.2

### Community 144 - "Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB)"
Cohesion: 0.40
Nodes (4): Nâng cấp đã thực hiện, Phát hiện trung thực trước nâng cấp, Session 023 — Nâng cấp Native Flutter (`apps/mobile/`) sẵn sàng biên dịch APK thật (~30–55 MB), Trạng thái biên dịch APK Flutter thật (báo cáo trung thực)

### Community 145 - "Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ"
Cohesion: 0.40
Nodes (4): Kết quả tự kiểm thử toàn diện, Nâng cấp & Hoàn thiện gói CH Play, Session 021 — CaloLens v1.5 & Hồ sơ CH Play đầy đủ, Trung thực về APK/AAB & CH Play

### Community 146 - "Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật"
Cohesion: 0.40
Nodes (4): 7 lỗi nghiêm trọng đã phát hiện và sửa triệt để, Cải tiến build APK Android, Session 024 — Kiểm toán sâu toàn bộ 65 file Dart trước khi build APK thật, Xác nhận trung thực

### Community 147 - "v1/auth.py"
Cohesion: 0.17
Nodes (7): delete_account(), export_account_data(), get_current_profile(), GuestMigrationRequest, migrate_guest_meals(), ProfileUpdateRequest, update_current_profile()

### Community 148 - "Food Segmentation"
Cohesion: 0.67
Nodes (3): Chỉ số đánh giá, Food Segmentation, Hướng tiếp cận

### Community 151 - "Session 014 — CaloLens v8"
Cohesion: 0.50
Nodes (3): Kiểm thử, Nâng cấp đã triển khai & xác minh live, Session 014 — CaloLens v8

### Community 154 - "reset_store_for_tests"
Cohesion: 0.14
Nodes (10): reset_store_for_tests(), _setup(), test_guest_migration_prevents_duplicates(), test_user_isolation_and_profile_lifecycle(), test_categories_endpoint_pagination_search_and_calculate_api(), _setup(), test_diacritic_insensitive_vietnamese_search_and_custom_food(), _StubVLMProvider (+2 more)

### Community 155 - "._seed_foods_if_empty"
Cohesion: 0.29
Nodes (3): Các nâng cấp chính, Session 008 — Deep 134-Item Catalog Upgrade, Fruit Edible-Basis & Matcher Bugfix, Xác minh

## Knowledge Gaps
- **313 isolated node(s):** `_barcodeInput`, `createState`, `dispose`, `_error`, `_loading` (+308 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1130 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SQLiteStore` connect `SQLiteStore` to `typing`, `AuthenticatedUser`, `create_custom_food`, `FoodItemPrediction`, `RateLimitMiddleware`, `AuthenticatedUser`, `Current-Progress.md`, `nutrition_calculator.py`, `feedback.py`, `AppError`, `recipes.py`, `v1/auth.py`, `update_meal`, `get_daily_nutrition`, `reset_store_for_tests`, `._seed_foods_if_empty`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 51 inferred relationships involving `SQLiteStore` (e.g. with `admin_list_audit_logs()` and `admin_list_feedback()`) actually correct?**
  _`SQLiteStore` has 51 INFERRED edges - model-reasoned connections that need verification._
- **What connects `_barcodeInput`, `createState`, `dispose` to the rest of the system?**
  _313 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.09071117561683599 - nodes in this community are weakly interconnected._
- **Why does `FoodRecognitionProvider` connect `AuthenticatedUser` to `typing`, `hybrid_router.py`, `Current-Progress.md`, `AI Pipeline & Nutrition Rules`, `Model-Evaluation.md`, `test_audit_fixes.py`, `test_scans_portion_clarify.py`, `_RecordingMultiAngleProvider`, `FoodAnalysisResponse`, `test_vlm_pipeline_upgrade.py`, `image_quality.py`, `reset_store_for_tests`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `FoodAnalysisResponse` (e.g. with `HuggingFaceInferenceProvider` and `HuggingFaceLocalProvider`) actually correct?**
  _`FoodAnalysisResponse` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `SQLiteStore` be split into smaller, more focused modules?**
  _Cohesion score 0.08695652173913043 - nodes in this community are weakly interconnected._