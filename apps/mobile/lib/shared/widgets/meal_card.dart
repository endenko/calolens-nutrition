import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';

/// Card representing a recorded meal in the daily timeline.
class MealCard extends StatelessWidget {
  const MealCard({
    super.key,
    required this.title,
    required this.mealTime,
    required this.itemCount,
    this.caloriesKcal,
    this.onTap,
    this.onEdit,
    this.onDelete,
  });

  final String title;
  final String mealTime;
  final int itemCount;
  final double? caloriesKcal;
  final VoidCallback? onTap;
  final VoidCallback? onEdit;
  final VoidCallback? onDelete;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(AppSpacing.cardRadius),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.lg),
          child: Row(
            children: [
              Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: AppColors.lightMint,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Icon(Icons.restaurant, color: AppColors.primaryGreen),
              ),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(title, style: Theme.of(context).textTheme.titleLarge),
                    Text('$mealTime · $itemCount món'),
                  ],
                ),
              ),
              Text(
                caloriesKcal != null ? '${caloriesKcal!.round()} kcal' : 'Chưa rõ',
                style: AppTypography.numeric(
                  fontSize: 15,
                  color: AppColors.deepForest,
                ),
              ),
              if (onEdit != null || onDelete != null)
                PopupMenuButton<String>(
                  onSelected: (v) {
                    if (v == 'edit') onEdit?.call();
                    if (v == 'delete') onDelete?.call();
                  },
                  itemBuilder: (_) => const [
                    PopupMenuItem(value: 'edit', child: Text('Chỉnh sửa')),
                    PopupMenuItem(value: 'delete', child: Text('Xóa')),
                  ],
                ),
            ],
          ),
        ),
      ),
    );
  }
}
