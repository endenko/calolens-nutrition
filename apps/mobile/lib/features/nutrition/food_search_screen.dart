import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants/app_colors.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/storage/offline_food_catalog.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/empty_state.dart';
import '../../shared/widgets/food_item_card.dart';
import '../../shared/widgets/food_search_input.dart';
import '../../shared/widgets/loading_skeleton.dart';

/// SCREEN 20 — Offline-first Food Search using bundled 170 Vietnamese foods.
/// Works 100% offline with zero network dependency; tap any food to log a portion.
class FoodSearchScreen extends ConsumerStatefulWidget {
  const FoodSearchScreen({super.key});

  @override
  ConsumerState<FoodSearchScreen> createState() => _FoodSearchScreenState();
}

class _FoodSearchScreenState extends ConsumerState<FoodSearchScreen> {
  final TextEditingController _controller = TextEditingController();
  bool _loading = true;
  String? _selectedCategory;
  List<Map<String, dynamic>> _items = const [];

  @override
  void initState() {
    super.initState();
    _initCatalog();
  }

  Future<void> _initCatalog() async {
    await OfflineFoodCatalog.instance.ensureLoaded();
    if (!mounted) return;
    setState(() {
      _items = OfflineFoodCatalog.instance.search('', limit: 40);
      _loading = false;
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _search(String query) {
    setState(() {
      _items = OfflineFoodCatalog.instance.search(
        query,
        category: _selectedCategory,
        limit: 60,
      );
    });
  }

  Future<void> _openPortionSheet(Map<String, dynamic> food) async {
    final servingUnits = food['serving_units'] as List<dynamic>? ?? const [];
    final defaultG = servingUnits.isNotEmpty
        ? ((servingUnits.first as Map)['grams_per_unit'] as num?)?.toDouble() ?? 100.0
        : 100.0;
    double grams = defaultG.clamp(10.0, 600.0);
    String mealType = 'lunch';

    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
      ),
      builder: (ctx) {
        return StatefulBuilder(
          builder: (ctx, setSheetState) {
            final scaled = OfflineFoodCatalog.scaleNutrients(food, grams);
            final kcal = scaled['calories_kcal'];
            return Padding(
              padding: EdgeInsets.fromLTRB(
                AppSpacing.lg,
                AppSpacing.lg,
                AppSpacing.lg,
                AppSpacing.xl + MediaQuery.of(ctx).viewInsets.bottom,
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    food['name_vi']?.toString() ?? '',
                    style: Theme.of(ctx).textTheme.titleLarge,
                  ),
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    kcal == null
                        ? 'Chưa có dữ liệu năng lượng'
                        : '≈ ${kcal.round()} kcal · ${grams.round()} g (ước tính ±15%)',
                    style: Theme.of(ctx).textTheme.bodyMedium?.copyWith(
                          color: AppColors.primaryGreen,
                          fontWeight: FontWeight.w700,
                        ),
                  ),
                  Slider(
                    value: grams,
                    min: 10,
                    max: 600,
                    divisions: 59,
                    label: '${grams.round()} g',
                    onChanged: (v) => setSheetState(() => grams = v),
                  ),
                  Wrap(
                    spacing: AppSpacing.sm,
                    children: [
                      for (final entry in const {
                        'breakfast': 'Bữa sáng',
                        'lunch': 'Bữa trưa',
                        'dinner': 'Bữa tối',
                        'snack': 'Bữa phụ',
                      }.entries)
                        ChoiceChip(
                          label: Text(entry.value),
                          selected: mealType == entry.key,
                          onSelected: (_) => setSheetState(() => mealType = entry.key),
                        ),
                    ],
                  ),
                  const SizedBox(height: AppSpacing.md),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceAround,
                    children: [
                      _macroPill(ctx, 'Đạm', scaled['protein_g']),
                      _macroPill(ctx, 'Carb', scaled['carbs_g']),
                      _macroPill(ctx, 'Béo', scaled['fat_g']),
                      _macroPill(ctx, 'Xơ', scaled['fiber_g']),
                    ],
                  ),
                  const SizedBox(height: AppSpacing.lg),
                  FilledButton(
                    onPressed: () async {
                      final now = DateTime.now();
                      final hh = now.hour.toString().padLeft(2, '0');
                      final mm = now.minute.toString().padLeft(2, '0');
                      await LocalMealStore.instance.addMeal({
                        'food_id': food['food_id'],
                        'title': food['name_vi'],
                        'meal_type': mealType,
                        'edible_weight_g': grams.roundToDouble(),
                        'consumed_at': '$hh:$mm',
                        'totals': scaled,
                        'items': [
                          {'food_id': food['food_id'], 'weight_g': grams.roundToDouble()},
                        ],
                      });
                      if (!ctx.mounted) return;
                      Navigator.of(ctx).pop();
                      if (!mounted) return;
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('Đã lưu ${food['name_vi']} (${grams.round()} g)')),
                      );
                    },
                    child: const Text('Lưu vào nhật ký'),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }

  Widget _macroPill(BuildContext ctx, String label, double? val) {
    return Column(
      children: [
        Text(label, style: Theme.of(ctx).textTheme.bodySmall),
        Text(
          val == null ? '—' : '${val.toStringAsFixed(1)} g',
          style: Theme.of(ctx).textTheme.labelLarge,
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final cats = OfflineFoodCatalog.instance.categories;
    return Scaffold(
      appBar: AppBar(title: const Text('Tìm kiếm 170 món Việt')),
      body: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          children: [
            FoodSearchInput(controller: _controller, onChanged: _search),
            const SizedBox(height: AppSpacing.sm),
            SizedBox(
              height: 40,
              child: ListView(
                scrollDirection: Axis.horizontal,
                children: [
                  Padding(
                    padding: const EdgeInsets.only(right: AppSpacing.xs),
                    child: ChoiceChip(
                      label: const Text('Tất cả'),
                      selected: _selectedCategory == null,
                      onSelected: (_) {
                        setState(() => _selectedCategory = null);
                        _search(_controller.text);
                      },
                    ),
                  ),
                  for (final c in cats)
                    Padding(
                      padding: const EdgeInsets.only(right: AppSpacing.xs),
                      child: ChoiceChip(
                        label: Text(c['name_vi']?.toString() ?? ''),
                        selected: _selectedCategory == c['slug'],
                        onSelected: (_) {
                          setState(() => _selectedCategory = c['slug']?.toString());
                          _search(_controller.text);
                        },
                      ),
                    ),
                ],
              ),
            ),
            const SizedBox(height: AppSpacing.md),
            Expanded(
              child: _loading
                  ? const LoadingSkeleton(count: 4)
                  : _items.isEmpty
                      ? const EmptyState(
                          icon: Icons.search,
                          title: 'Không tìm thấy món phù hợp',
                          message: 'Hỗ trợ tìm kiếm có/không dấu (ví dụ: com tam, pho bo, bơ, bò).',
                        )
                      : ListView.builder(
                          itemCount: _items.length,
                          itemBuilder: (_, i) {
                            final item = _items[i];
                            final nutr = Map<String, dynamic>.from(
                              item['nutrients_per_100g'] as Map? ?? const {},
                            );
                            final kcalRaw = nutr['calories_kcal'];
                            final kcal =
                                kcalRaw == null ? null : double.tryParse(kcalRaw.toString());
                            return InkWell(
                              borderRadius: BorderRadius.circular(20),
                              onTap: () => _openPortionSheet(item),
                              child: FoodItemCard(
                                name: item['name_vi']?.toString() ?? '',
                                weightG: 100,
                                caloriesKcal: kcal,
                                sourceLabel: item['data_source']?.toString() ?? 'calolens_vn_seed',
                                uncertainty: 'medium',
                              ),
                            );
                          },
                        ),
            ),
          ],
        ),
      ),
    );
  }
}
