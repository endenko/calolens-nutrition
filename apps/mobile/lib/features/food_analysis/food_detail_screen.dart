import 'package:flutter/material.dart';

import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/confidence_indicator.dart';

/// SCREEN 13 — Food Detail showing source traceability and uncertainty.
class FoodDetailScreen extends StatelessWidget {
  const FoodDetailScreen({
    super.key,
    this.foodName = 'Chưa chọn món ăn',
    this.sourceLabel = 'Chưa có nguồn',
    this.uncertainty = 'high',
  });

  final String foodName;
  final String sourceLabel;
  final String uncertainty;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Chi tiết món ăn')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          Text(foodName, style: Theme.of(context).textTheme.headlineMedium),
          const SizedBox(height: AppSpacing.sm),
          Text('Nguồn dinh dưỡng: $sourceLabel'),
          const SizedBox(height: AppSpacing.sm),
          ConfidenceIndicator(uncertainty: uncertainty),
        ],
      ),
    );
  }
}
