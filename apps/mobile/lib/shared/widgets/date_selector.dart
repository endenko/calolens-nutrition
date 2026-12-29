import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';

/// Horizontal 7-day selector strip matching the Home & Diary UI references.
class DateSelector extends StatelessWidget {
  const DateSelector({
    super.key,
    required this.selectedIndex,
    required this.onSelected,
    this.dayLabels = const ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'],
  });

  final int selectedIndex;
  final ValueChanged<int> onSelected;
  final List<String> dayLabels;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        for (var i = 0; i < dayLabels.length; i++)
          GestureDetector(
            onTap: () => onSelected(i),
            child: Container(
              width: 44,
              height: 56,
              decoration: BoxDecoration(
                color: selectedIndex == i ? AppColors.deepForest : AppColors.cardWhite,
                borderRadius: BorderRadius.circular(14),
              ),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text(
                    dayLabels[i],
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w600,
                      color: selectedIndex == i ? Colors.white : AppColors.textSecondary,
                    ),
                  ),
                  Text(
                    '${20 + i}',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      color: selectedIndex == i ? Colors.white : AppColors.textPrimary,
                    ),
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }
}
