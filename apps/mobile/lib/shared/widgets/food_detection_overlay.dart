import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';

/// Interactive overlay displaying food labels/bounding boxes on a meal photograph.
class FoodDetectionOverlay extends StatelessWidget {
  const FoodDetectionOverlay({
    super.key,
    required this.labels,
    this.selectedIndex,
    this.onSelect,
  });

  final List<String> labels;
  final int? selectedIndex;
  final ValueChanged<int>? onSelect;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 220,
      decoration: BoxDecoration(
        color: AppColors.deepForest.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: AppColors.mintGreen, width: 2),
      ),
      child: Stack(
        children: [
          const Center(
            child: Icon(Icons.photo_camera_outlined, size: 56, color: AppColors.primaryGreen),
          ),
          Padding(
            padding: const EdgeInsets.all(12),
            child: Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (var i = 0; i < labels.length; i++)
                  ChoiceChip(
                    label: Text(labels[i]),
                    selected: selectedIndex == i,
                    onSelected: (_) => onSelect?.call(i),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
