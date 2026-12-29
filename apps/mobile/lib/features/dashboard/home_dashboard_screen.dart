import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';
import '../../core/providers/app_providers.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/storage/offline_food_catalog.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/date_selector.dart';
import '../../shared/widgets/error_message.dart';
import '../../shared/widgets/loading_skeleton.dart';
import '../../shared/widgets/macro_nutrient_card.dart';
import '../../shared/widgets/meal_card.dart';
import '../../shared/widgets/meal_timeline.dart';
import '../../shared/widgets/nutrition_summary_card.dart';

/// SCREEN 07 — Home Dashboard wired to `/api/v1/nutrition/daily` and `/api/v1/meals`.
class HomeDashboardScreen extends ConsumerStatefulWidget {
  const HomeDashboardScreen({super.key});

  @override
  ConsumerState<HomeDashboardScreen> createState() => _HomeDashboardScreenState();
}

class _HomeDashboardScreenState extends ConsumerState<HomeDashboardScreen> {
  int _selectedDay = 4;
  bool _loading = false;
  bool _neutralMode = false;
  String? _error;
  double _calories = 0;
  double _protein = 0;
  double _carbs = 0;
  double _fat = 0;
  double _fiber = 0;
  int _waterMl = 0;
  List<Map<String, dynamic>> _meals = const [];
  List<Map<String, dynamic>> _insights = const [];

  @override
  void initState() {
    super.initState();
    _loadDashboard();
  }

  double _asDouble(Object? raw) => raw == null ? 0 : (double.tryParse(raw.toString()) ?? 0);

  Future<void> _loadDashboard() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      await OfflineFoodCatalog.instance.ensureLoaded();
      final localMeals = await LocalMealStore.instance.loadMeals();
      final water = await LocalMealStore.instance.loadWaterMl();
      if (localMeals.isNotEmpty) {
        double k = 0, p = 0, c = 0, f = 0, fb = 0;
        for (final m in localMeals) {
          final tot = Map<String, dynamic>.from(m['totals'] as Map? ?? const {});
          k += _asDouble(tot['calories_kcal']);
          p += _asDouble(tot['protein_g']);
          c += _asDouble(tot['carbs_g']);
          f += _asDouble(tot['fat_g']);
          fb += _asDouble(tot['fiber_g']);
        }
        setState(() {
          _calories = k;
          _protein = p;
          _carbs = c;
          _fat = f;
          _fiber = fb;
          _waterMl = water;
          _meals = localMeals;
          _insights = [
            {
              'message':
                  'Đã ghi ${localMeals.length} món hôm nay (lưu cục bộ trên máy). Nước uống: $water ml.',
            },
          ];
        });
        return;
      }
      final api = ref.read(apiClientProvider);
      final dailyResp = await api.get('/nutrition/daily');
      final mealsResp = await api.get('/meals');
      final daily = Map<String, dynamic>.from(dailyResp.data as Map);
      final totals = Map<String, dynamic>.from(daily['totals'] as Map? ?? const {});
      final rawInsights = List<dynamic>.from(daily['insights'] as List? ?? const []);
      final mealsData = Map<String, dynamic>.from(mealsResp.data as Map);
      final rawMeals = List<dynamic>.from(mealsData['items'] as List? ?? const []);
      setState(() {
        _calories = _asDouble(totals['calories_kcal']);
        _protein = _asDouble(totals['protein_g']);
        _carbs = _asDouble(totals['carbs_g']);
        _fat = _asDouble(totals['fat_g']);
        _fiber = _asDouble(totals['fiber_g']);
        _waterMl = water;
        _insights = rawInsights.map((e) => Map<String, dynamic>.from(e as Map)).toList();
        _meals = rawMeals.map((e) => Map<String, dynamic>.from(e as Map)).toList();
      });
    } catch (_) {
      final water = await LocalMealStore.instance.loadWaterMl();
      setState(() {
        _waterMl = water;
        _error = null;
        _insights = [
          {
            'message':
                'Chế độ Offline-first sẵn sàng với 170 món Việt đã tích hợp sẵn trong app. Nước hôm nay: $water ml.',
          },
        ];
      });
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: _loadDashboard,
          child: ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text('CaloLens', style: Theme.of(context).textTheme.headlineMedium),
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      IconButton(
                        tooltip: 'Chế độ nhật ký trung lập',
                        icon: Icon(
                          _neutralMode ? Icons.visibility_off_outlined : Icons.visibility_outlined,
                        ),
                        onPressed: () => setState(() => _neutralMode = !_neutralMode),
                      ),
                      IconButton(
                        tooltip: 'Trợ lý dinh dưỡng',
                        icon: const Icon(Icons.chat_bubble_outline_rounded),
                        onPressed: () => context.push('/assistant'),
                      ),
                    ],
                  ),
                ],
              ),
              const SizedBox(height: AppSpacing.sm),
              Text('Hôm nay bạn đã ăn gì rồi?', style: Theme.of(context).textTheme.headlineLarge),
              const SizedBox(height: AppSpacing.lg),
              DateSelector(
                selectedIndex: _selectedDay,
                onSelected: (i) {
                  setState(() => _selectedDay = i);
                  _loadDashboard();
                },
              ),
              const SizedBox(height: AppSpacing.lg),
              if (_error != null) ...[
                ErrorMessage(message: _error!, onRetry: _loadDashboard),
                const SizedBox(height: AppSpacing.md),
              ],
              if (_loading)
                const LoadingSkeleton(count: 2)
              else
                NutritionSummaryCard(
                  consumedKcal: _calories,
                  neutralMode: _neutralMode,
                  rangeLabel: _meals.isEmpty
                      ? 'Chưa có bữa ăn nào được xác nhận hôm nay'
                      : 'Từ ${_meals.length} bữa ăn đã xác nhận',
                ),
              const SizedBox(height: AppSpacing.lg),
              Row(
                children: [
                  Expanded(
                    child: MacroNutrientCard(
                      label: 'Đạm',
                      grams: _protein,
                      color: AppColors.protein,
                      icon: Icons.egg_alt_outlined,
                    ),
                  ),
                  const SizedBox(width: AppSpacing.sm),
                  Expanded(
                    child: MacroNutrientCard(
                      label: 'Tinh bột',
                      grams: _carbs,
                      color: AppColors.carbs,
                      icon: Icons.rice_bowl_outlined,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: AppSpacing.sm),
              Row(
                children: [
                  Expanded(
                    child: MacroNutrientCard(
                      label: 'Chất béo',
                      grams: _fat,
                      color: AppColors.fat,
                      icon: Icons.water_drop_outlined,
                    ),
                  ),
                  const SizedBox(width: AppSpacing.sm),
                  Expanded(
                    child: MacroNutrientCard(
                      label: 'Chất xơ',
                      grams: _fiber,
                      color: AppColors.fiber,
                      icon: Icons.eco_outlined,
                    ),
                  ),
                ],
              ),
              if (_insights.isNotEmpty) ...[
                const SizedBox(height: AppSpacing.xl),
                Text('Nhận xét hôm nay', style: Theme.of(context).textTheme.titleLarge),
                const SizedBox(height: AppSpacing.sm),
                for (final ins in _insights)
                  Card(
                    color: AppColors.lightMint,
                    child: Padding(
                      padding: const EdgeInsets.all(AppSpacing.md),
                      child: Text(ins['message']?.toString() ?? ''),
                    ),
                  ),
              ],
              const SizedBox(height: AppSpacing.xl),
              Text('Thao tác nhanh', style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: AppSpacing.sm),
              Wrap(
                spacing: AppSpacing.sm,
                runSpacing: AppSpacing.sm,
                children: [
                  ActionChip(
                    avatar: const Icon(Icons.camera_alt_outlined),
                    label: const Text('Chụp ảnh AI'),
                    onPressed: () => context.push('/camera'),
                  ),
                  ActionChip(
                    avatar: const Icon(Icons.qr_code_scanner),
                    label: const Text('Quét mã vạch'),
                    onPressed: () => context.push('/barcode'),
                  ),
                  ActionChip(
                    avatar: const Icon(Icons.document_scanner_outlined),
                    label: const Text('Quét nhãn OCR'),
                    onPressed: () => context.push('/ocr'),
                  ),
                  ActionChip(
                    avatar: const Icon(Icons.search),
                    label: const Text('Tìm món'),
                    onPressed: () => context.push('/search'),
                  ),
                  ActionChip(
                    avatar: const Icon(Icons.water_drop),
                    label: Text('+250 ml nước ($_waterMl ml)'),
                    onPressed: () async {
                      final next = await LocalMealStore.instance.addWaterMl(250);
                      setState(() => _waterMl = next);
                    },
                  ),
                  ActionChip(
                    avatar: const Icon(Icons.menu_book),
                    label: const Text('Công thức'),
                    onPressed: () => context.push('/recipes'),
                  ),
                ],
              ),
              const SizedBox(height: AppSpacing.xl),
              Text('Bữa ăn hôm nay', style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: AppSpacing.sm),
              MealTimeline(
                children: [
                  for (final m in _meals)
                    MealCard(
                      title: m['title']?.toString() ?? m['meal_type']?.toString() ?? 'Bữa ăn',
                      mealTime: m['consumed_at']?.toString() ?? '',
                      itemCount: (m['items'] as List? ?? const []).length,
                      caloriesKcal: (m['totals'] is Map)
                          ? double.tryParse('${(m['totals'] as Map)['calories_kcal'] ?? ''}')
                          : null,
                      onTap: () => context.go('/diary'),
                    ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
