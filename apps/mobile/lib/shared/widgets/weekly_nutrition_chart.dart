import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';

/// Weekly calorie bar chart distinguishing unrecorded days (null) from 0 kcal.
class WeeklyNutritionChart extends StatelessWidget {
  const WeeklyNutritionChart({
    super.key,
    required this.dailyCalories,
    this.labels = const ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'],
  });

  final List<double?> dailyCalories;
  final List<String> labels;

  @override
  Widget build(BuildContext context) {
    final maxVal = dailyCalories
        .whereType<double>()
        .fold<double>(2000, (prev, e) => e > prev ? e : prev);
    return SizedBox(
      height: 180,
      child: BarChart(
        BarChartData(
          maxY: maxVal * 1.15,
          barGroups: [
            for (var i = 0; i < dailyCalories.length; i++)
              BarChartGroupData(
                x: i,
                barRods: [
                  BarChartRodData(
                    toY: dailyCalories[i] ?? 0,
                    color: dailyCalories[i] == null
                        ? AppColors.textSecondary.withValues(alpha: 0.2)
                        : AppColors.primaryGreen,
                    width: 22,
                    borderRadius: BorderRadius.circular(8),
                  ),
                ],
              ),
          ],
          titlesData: FlTitlesData(
            topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                getTitlesWidget: (val, _) {
                  final idx = val.toInt();
                  return Text(idx >= 0 && idx < labels.length ? labels[idx] : '');
                },
              ),
            ),
          ),
          gridData: const FlGridData(show: true, drawVerticalLine: false),
          borderData: FlBorderData(show: false),
        ),
      ),
    );
  }
}
