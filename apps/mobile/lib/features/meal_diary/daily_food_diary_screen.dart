import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/storage/local_meal_store.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/date_selector.dart';
import '../../shared/widgets/empty_state.dart';
import '../../shared/widgets/loading_skeleton.dart';
import '../../shared/widgets/meal_card.dart';
import '../../shared/widgets/meal_timeline.dart';

/// SCREEN 18 — Offline-first Daily Food Diary backed by `LocalMealStore`.
class DailyFoodDiaryScreen extends ConsumerStatefulWidget {
  const DailyFoodDiaryScreen({super.key});

  @override
  ConsumerState<DailyFoodDiaryScreen> createState() => _DailyFoodDiaryScreenState();
}

class _DailyFoodDiaryScreenState extends ConsumerState<DailyFoodDiaryScreen> {
  int _selectedDay = 4;
  bool _loading = false;
  List<Map<String, dynamic>> _meals = const [];

  @override
  void initState() {
    super.initState();
    _loadMeals();
  }

  String _dateKeyForIndex(int idx) {
    final d = DateTime.now().subtract(Duration(days: 4 - idx));
    return '${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
  }

  Future<void> _loadMeals() async {
    setState(() => _loading = true);
    final items = await LocalMealStore.instance.loadMeals(
      dateKey: _dateKeyForIndex(_selectedDay),
    );
    if (!mounted) return;
    setState(() {
      _meals = items;
      _loading = false;
    });
  }

  Future<void> _deleteMeal(int index) async {
    await LocalMealStore.instance.deleteMeal(
      index,
      dateKey: _dateKeyForIndex(_selectedDay),
    );
    await _loadMeals();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Nhật ký'),
        actions: [
          IconButton(
            tooltip: 'Thêm món từ 170 món Việt',
            icon: const Icon(Icons.add),
            onPressed: () => context.push('/search'),
          ),
          IconButton(
            tooltip: 'Lịch bữa ăn',
            icon: const Icon(Icons.calendar_month_outlined),
            onPressed: () => context.push('/calendar'),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _loadMeals,
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            DateSelector(
              selectedIndex: _selectedDay,
              onSelected: (i) {
                setState(() => _selectedDay = i);
                _loadMeals();
              },
            ),
            const SizedBox(height: AppSpacing.xl),
            if (_loading)
              const LoadingSkeleton(count: 3)
            else if (_meals.isEmpty)
              const EmptyState(
                icon: Icons.restaurant_menu_outlined,
                title: 'Chưa có bữa ăn nào',
                message: 'Nhấn dấu + ở góc trên để thêm món từ 170 món Việt (offline).',
              )
            else
              MealTimeline(
                children: [
                  for (var i = 0; i < _meals.length; i++)
                    MealCard(
                      title: _meals[i]['title']?.toString() ??
                          _meals[i]['meal_type']?.toString() ??
                          'Bữa ăn',
                      mealTime: _meals[i]['consumed_at']?.toString() ?? '',
                      itemCount: (_meals[i]['items'] as List? ?? const []).length,
                      caloriesKcal: (_meals[i]['totals'] is Map)
                          ? double.tryParse(
                              '${(_meals[i]['totals'] as Map)['calories_kcal'] ?? ''}',
                            )
                          : null,
                      onDelete: () => _deleteMeal(i),
                    ),
                ],
              ),
          ],
        ),
      ),
    );
  }
}
