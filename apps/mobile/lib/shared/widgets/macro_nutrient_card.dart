import 'package:flutter/material.dart';

import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';

/// Interactive macronutrient summary card (always pairs color with icon + text label).
class MacroNutrientCard extends StatelessWidget {
  const MacroNutrientCard({
    super.key,
    required this.label,
    required this.grams,
    required this.color,
    required this.icon,
    this.referenceGrams,
    this.tooltip,
  });

  final String label;
  final double grams;
  final double? referenceGrams;
  final Color color;
  final IconData icon;
  final String? tooltip;

  @override
  Widget build(BuildContext context) {
    final progress = (referenceGrams != null && referenceGrams! > 0)
        ? (grams / referenceGrams!).clamp(0.0, 1.0)
        : 0.0;
    return Tooltip(
      message: tooltip ?? label,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(icon, color: color, size: 18),
                  const SizedBox(width: AppSpacing.xs),
                  Expanded(
                    child: Text(label, style: Theme.of(context).textTheme.bodyMedium),
                  ),
                ],
              ),
              const SizedBox(height: AppSpacing.xs),
              Text(
                referenceGrams != null
                    ? '${grams.toStringAsFixed(0)} / ${referenceGrams!.toStringAsFixed(0)} g'
                    : '${grams.toStringAsFixed(0)} g',
                style: AppTypography.numeric(fontSize: 15, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: AppSpacing.sm),
              ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: LinearProgressIndicator(
                  value: progress,
                  minHeight: 6,
                  backgroundColor: color.withValues(alpha: 0.2),
                  valueColor: AlwaysStoppedAnimation<Color>(color),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
