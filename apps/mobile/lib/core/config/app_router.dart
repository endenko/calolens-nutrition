import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../features/assistant/ai_nutrition_assistant_screen.dart';
import '../../features/authentication/login_screen.dart';
import '../../features/authentication/register_screen.dart';
import '../../features/barcode/barcode_scanner_screen.dart';
import '../../features/camera/ai_camera_scanner_screen.dart';
import '../../features/camera/gallery_selection_screen.dart';
import '../../features/camera/image_editor_screen.dart';
import '../../features/dashboard/home_dashboard_screen.dart';
import '../../features/favorites/favorite_foods_screen.dart';
import '../../features/food_analysis/ai_clarification_screen.dart';
import '../../features/food_analysis/food_detail_screen.dart';
import '../../features/food_analysis/food_detection_result_screen.dart';
import '../../features/food_analysis/meal_confirmation_screen.dart';
import '../../features/food_analysis/nutrition_summary_screen.dart';
import '../../features/food_analysis/portion_adjustment_screen.dart';
import '../../features/food_scanner/ai_processing_screen.dart';
import '../../features/food_scanner/before_after_scanner_screen.dart';
import '../../features/meal_diary/daily_food_diary_screen.dart';
import '../../features/meal_diary/meal_calendar_screen.dart';
import '../../features/meal_diary/water_tracking_screen.dart';
import '../../features/nutrition/food_search_screen.dart';
import '../../features/nutrition_ocr/nutrition_label_ocr_screen.dart';
import '../../features/onboarding/onboarding_screen.dart';
import '../../features/onboarding/splash_screen.dart';
import '../../features/profile/nutrition_preferences_screen.dart';
import '../../features/profile/personal_info_screen.dart';
import '../../features/profile/personal_profile_screen.dart';
import '../../features/recipes/recipe_analyzer_screen.dart';
import '../../features/settings/data_export_account_screen.dart';
import '../../features/settings/privacy_settings_screen.dart';
import '../../features/statistics/monthly_statistics_screen.dart';
import '../../features/statistics/weekly_statistics_screen.dart';
import '../../shared/widgets/main_bottom_nav_bar.dart';

/// GoRouter configuration mapping all 32 CaloLens screens (Master Prompt Section 17).
final GoRouter appRouter = GoRouter(
  initialLocation: '/splash',
  routes: [
    // 01-06 Onboarding & Auth
    GoRoute(path: '/splash', builder: (_, __) => const SplashScreen()),
    GoRoute(path: '/onboarding', builder: (_, __) => const OnboardingScreen()),
    GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
    GoRoute(path: '/register', builder: (_, __) => const RegisterScreen()),
    GoRoute(path: '/personal-info', builder: (_, __) => const PersonalInfoScreen()),
    GoRoute(path: '/preferences', builder: (_, __) => const NutritionPreferencesScreen()),

    // Main 5-tab Shell (Home, Diary, Floating Camera, Statistics, Profile)
    ShellRoute(
      builder: (context, state, child) => Scaffold(
        body: child,
        bottomNavigationBar: MainBottomNavBar(currentPath: state.uri.path),
      ),
      routes: [
        GoRoute(path: '/home', builder: (_, __) => const HomeDashboardScreen()),
        GoRoute(path: '/diary', builder: (_, __) => const DailyFoodDiaryScreen()),
        GoRoute(path: '/stats', builder: (_, __) => const WeeklyStatisticsScreen()),
        GoRoute(path: '/profile', builder: (_, __) => const PersonalProfileScreen()),
      ],
    ),

    // 08-17 Camera, Scanning & Analysis
    GoRoute(path: '/camera', builder: (_, __) => const AiCameraScannerScreen()),
    GoRoute(path: '/gallery', builder: (_, __) => const GallerySelectionScreen()),
    GoRoute(path: '/image-editor', builder: (_, __) => const ImageEditorScreen()),
    GoRoute(path: '/processing', builder: (_, __) => const AiProcessingScreen()),
    GoRoute(path: '/result', builder: (_, __) => const FoodDetectionResultScreen()),
    GoRoute(path: '/food-detail', builder: (_, __) => const FoodDetailScreen()),
    GoRoute(path: '/portion-adjust', builder: (_, __) => const PortionAdjustmentScreen()),
    GoRoute(path: '/clarify', builder: (_, __) => const AiClarificationScreen()),
    GoRoute(path: '/nutrition-summary', builder: (_, __) => const NutritionSummaryScreen()),
    GoRoute(path: '/confirm-meal', builder: (_, __) => const MealConfirmationScreen()),

    // 19-32 Diary, Tools, Analytics & Settings
    GoRoute(path: '/calendar', builder: (_, __) => const MealCalendarScreen()),
    GoRoute(path: '/search', builder: (_, __) => const FoodSearchScreen()),
    GoRoute(path: '/barcode', builder: (_, __) => const BarcodeScannerScreen()),
    GoRoute(path: '/ocr', builder: (_, __) => const NutritionLabelOcrScreen()),
    GoRoute(path: '/recipes', builder: (_, __) => const RecipeAnalyzerScreen()),
    GoRoute(path: '/favorites', builder: (_, __) => const FavoriteFoodsScreen()),
    GoRoute(path: '/before-after', builder: (_, __) => const BeforeAfterScannerScreen()),
    GoRoute(path: '/stats/monthly', builder: (_, __) => const MonthlyStatisticsScreen()),
    GoRoute(path: '/water', builder: (_, __) => const WaterTrackingScreen()),
    GoRoute(path: '/assistant', builder: (_, __) => const AiNutritionAssistantScreen()),
    GoRoute(path: '/settings/privacy', builder: (_, __) => const PrivacySettingsScreen()),
    GoRoute(path: '/settings/account', builder: (_, __) => const DataExportAccountScreen()),
  ],
);
