import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_typography.dart';

/// Circular daily calorie progress indicator (supports neutral diary mode).
class CalorieProgressRing extends StatelessWidget {
  const CalorieProgressRing({
    super.key,
    required this.consumedKcal,
    this.targetKcal,
    this.size = 112,
    this.neutralMode = false,
  });

  final double consumedKcal;
  final double? targetKcal;
  final double size;
  final bool neutralMode;

  @override
  Widget build(BuildContext context) {
    final progress = (!neutralMode && targetKcal != null && targetKcal! > 0)
        ? (consumedKcal / targetKcal!).clamp(0.0, 1.0)
        : 0.0;
    final pctLabel = neutralMode || targetKcal == null
        ? 'Nhật ký'
        : '${(progress * 100).round()}%';

    return SizedBox(
      width: size,
      height: size,
      child: Stack(
        alignment: Alignment.center,
        children: [
          SizedBox(
            width: size,
            height: size,
            child: CircularProgressIndicator(
              value: neutralMode ? 1.0 : progress,
              strokeWidth: 10,
              backgroundColor: Colors.white24,
              valueColor: const AlwaysStoppedAnimation<Color>(Color(0xFFC5F267)),
            ),
          ),
          Text(
            pctLabel,
            style: AppTypography.numeric(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
        ],
      ),
    );
  }
}
