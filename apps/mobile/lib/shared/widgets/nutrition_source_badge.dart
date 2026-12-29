import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';
import 'confidence_indicator.dart';

/// Displays traceable nutrition data source badge alongside uncertainty indicator.
class NutritionSourceBadge extends StatelessWidget {
  const NutritionSourceBadge({
    super.key,
    required this.sourceLabel,
    this.uncertainty = 'medium',
  });

  final String sourceLabel;
  final String uncertainty;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 8,
      runSpacing: 4,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
          decoration: BoxDecoration(
            color: AppColors.lightMint,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Text(
            sourceLabel,
            style: const TextStyle(fontSize: 11, color: AppColors.deepForest),
          ),
        ),
        ConfidenceIndicator(uncertainty: uncertainty),
      ],
    );
  }
}
