import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';

/// Displays honest uncertainty level using icon + text (never color alone).
class ConfidenceIndicator extends StatelessWidget {
  const ConfidenceIndicator({
    super.key,
    required this.uncertainty,
  });

  final String uncertainty;

  @override
  Widget build(BuildContext context) {
    final (label, icon, color) = switch (uncertainty) {
      'low' => ('Sai số thấp', Icons.check_circle_outline, AppColors.primaryGreen),
      'medium' => ('Ước tính trung bình', Icons.info_outline, AppColors.carbs),
      _ => ('Cần kiểm tra thêm', Icons.warning_amber_rounded, AppColors.error),
    };
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 16, color: color),
        const SizedBox(width: 4),
        Text(label, style: TextStyle(color: color, fontSize: 12, fontWeight: FontWeight.w600)),
      ],
    );
  }
}
