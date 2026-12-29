import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';
import 'nutrition_source_badge.dart';

/// Card displaying an individual recognized or confirmed food item.
class FoodItemCard extends StatelessWidget {
  const FoodItemCard({
    super.key,
    required this.name,
    required this.weightG,
    this.caloriesKcal,
    this.sourceLabel = 'Chưa có nguồn',
    this.uncertainty = 'medium',
    this.onEdit,
    this.onDelete,
  });

  final String name;
  final double weightG;
  final double? caloriesKcal;
  final String sourceLabel;
  final String uncertainty;
  final VoidCallback? onEdit;
  final VoidCallback? onDelete;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.md),
        child: Row(
          children: [
            const CircleAvatar(
              backgroundColor: AppColors.lightMint,
              child: Icon(Icons.lunch_dining, color: AppColors.primaryGreen),
            ),
            const SizedBox(width: AppSpacing.md),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(name, style: Theme.of(context).textTheme.bodyLarge),
                  const SizedBox(height: 2),
                  Text(
                    caloriesKcal != null
                        ? '${weightG.round()} g · ≈ ${caloriesKcal!.round()} kcal'
                        : '${weightG.round()} g · Chưa có kcal',
                    style: AppTypography.numeric(fontSize: 13),
                  ),
                  const SizedBox(height: AppSpacing.xs),
                  NutritionSourceBadge(sourceLabel: sourceLabel, uncertainty: uncertainty),
                ],
              ),
            ),
            if (onEdit != null)
              IconButton(
                tooltip: 'Chỉnh khẩu phần',
                icon: const Icon(Icons.edit_outlined),
                onPressed: onEdit,
              ),
            if (onDelete != null)
              IconButton(
                tooltip: 'Xóa món',
                icon: const Icon(Icons.delete_outline, color: AppColors.error),
                onPressed: onDelete,
              ),
          ],
        ),
      ),
    );
  }
}
