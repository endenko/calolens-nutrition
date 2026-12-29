import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/storage/local_meal_store.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/loading_skeleton.dart';
import '../../shared/widgets/weekly_nutrition_chart.dart';

/// SCREEN 26 — Offline-first Weekly Statistics computed directly from `LocalMealStore`.
/// Never coerces unrecorded days to 0 kcal in the average.
class WeeklyStatisticsScreen extends ConsumerStatefulWidget {
  const WeeklyStatisticsScreen({super.key});

  @override
  ConsumerState<WeeklyStatisticsScreen> createState() => _WeeklyStatisticsScreenState();
}

class _WeeklyStatisticsScreenState extends ConsumerState<WeeklyStatisticsScreen> {
  String _preset = 'last_7_days';
  bool _loading = false;
  int _recordedDays = 0;
  int _totalDays = 7;
  double? _avgKcal;
  List<double?> _series = const [null, null, null, null, null, null, null];
  Map<String, int>? _macroPct;

  @override
  void initState() {
    super.initState();
    _loadStats();
  }

  Future<void> _loadStats() async {
    setState(() => _loading = true);
    final days = _preset == 'last_7_days' ? 7 : 30;
    final now = DateTime.now();
    final series = <double?>[];
    int recorded = 0;
    double sumK = 0, sumP = 0, sumC = 0, sumF = 0;

    for (var i = days - 1; i >= 0; i--) {
      final d = now.subtract(Duration(days: i));
      final key =
          '${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
      final meals = await LocalMealStore.instance.loadMeals(dateKey: key);
      if (meals.isEmpty) {
        series.add(null);
        continue;
      }
      recorded++;
      double dayK = 0;
      for (final m in meals) {
        final tot = Map<String, dynamic>.from(m['totals'] as Map? ?? const {});
        dayK += double.tryParse('${tot['calories_kcal'] ?? 0}') ?? 0;
        sumP += double.tryParse('${tot['protein_g'] ?? 0}') ?? 0;
        sumC += double.tryParse('${tot['carbs_g'] ?? 0}') ?? 0;
        sumF += double.tryParse('${tot['fat_g'] ?? 0}') ?? 0;
      }
      sumK += dayK;
      series.add(dayK);
    }

    final macroKcal = sumP * 4 + sumC * 4 + sumF * 9;
    Map<String, int>? pct;
    if (macroKcal > 0) {
      final pp = ((sumP * 4 / macroKcal) * 100).round();
      final cp = ((sumC * 4 / macroKcal) * 100).round();
      pct = {'protein_pct': pp, 'carbs_pct': cp, 'fat_pct': (100 - pp - cp).clamp(0, 100)};
    }

    if (!mounted) return;
    setState(() {
      _recordedDays = recorded;
      _totalDays = days;
      _avgKcal = recorded > 0 ? sumK / recorded : null;
      _series = series;
      _macroPct = pct;
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final chartSlice = _series.length > 7 ? _series.sublist(_series.length - 7) : _series;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Thống kê'),
        actions: [
          TextButton(
            onPressed: () => context.push('/stats/monthly'),
            child: const Text('Tháng'),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.lg),
        children: [
          SegmentedButton<String>(
            segments: const [
              ButtonSegment(value: 'last_7_days', label: Text('7 ngày')),
              ButtonSegment(value: 'last_30_days', label: Text('30 ngày')),
            ],
            selected: {_preset},
            onSelectionChanged: (s) {
              setState(() => _preset = s.first);
              _loadStats();
            },
          ),
          const SizedBox(height: AppSpacing.lg),
          Text(
            'Đã ghi $_recordedDays/$_totalDays ngày'
            '${_avgKcal == null ? '' : ' · TB ${_avgKcal!.round()} kcal/ngày'}',
            style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
          ),
          const SizedBox(height: AppSpacing.xs),
          const Text('Ngày chưa ghi nhận được hiển thị trống và không tính vào trung bình.'),
          const SizedBox(height: AppSpacing.lg),
          if (_loading)
            const LoadingSkeleton(height: 180, count: 1)
          else
            WeeklyNutritionChart(dailyCalories: chartSlice),
          if (_macroPct != null) ...[
            const SizedBox(height: AppSpacing.xl),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Phân bổ macros (ngày có ghi nhận)',
                        style: Theme.of(context).textTheme.titleLarge),
                    const SizedBox(height: AppSpacing.sm),
                    Text('Đạm: ${_macroPct!['protein_pct']}% · '
                        'Tinh bột: ${_macroPct!['carbs_pct']}% · '
                        'Chất béo: ${_macroPct!['fat_pct']}%'),
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}
