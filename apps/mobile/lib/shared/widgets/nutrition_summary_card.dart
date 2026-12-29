import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';
import 'calorie_progress_ring.dart';

/// Hero Deep Forest summary card shown on Home Dashboard.
class NutritionSummaryCard extends StatelessWidget {
  const NutritionSummaryCard({
    super.key,
    required this.consumedKcal,
    this.targetKcal,
    this.neutralMode = false,
    this.rangeLabel,
  });

  final double consumedKcal;
  final double? targetKcal;
  final bool neutralMode;
  final String? rangeLabel;

  @override
  Widget build(BuildContext context) {
    final remaining = (!neutralMode && targetKcal != null)
        ? (targetKcal! - consumedKcal).clamp(0.0, targetKcal!)
        : null;
    return Container(
      padding: const EdgeInsets.all(AppSpacing.xl),
      decoration: BoxDecoration(
        color: AppColors.deepForest,
        borderRadius: BorderRadius.circular(AppSpacing.cardRadius),
      ),
      child: Row(
        children: [
          CalorieProgressRing(
            consumedKcal: consumedKcal,
            targetKcal: targetKcal,
            neutralMode: neutralMode,
          ),
          const SizedBox(width: AppSpacing.xl),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Năng lượng ước tính hôm nay',
                  style: TextStyle(color: AppColors.mintGreen, fontSize: 13),
                ),
                const SizedBox(height: 4),
                Text(
                  '${consumedKcal.round()} kcal',
                  style: AppTypography.numeric(
                    fontSize: 28,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                if (rangeLabel != null)
                  Text(
                    rangeLabel!,
                    style: const TextStyle(color: AppColors.mintGreen, fontSize: 12),
                  ),
                if (remaining != null) ...[
                  const SizedBox(height: AppSpacing.sm),
                  Chip(
                    backgroundColor: const Color(0xFFC5F267),
                    label: Text(
                      'Còn lại ${remaining.round()} kcal',
                      style: const TextStyle(
                        color: AppColors.deepForest,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ],
      ),
    );
  }
}
