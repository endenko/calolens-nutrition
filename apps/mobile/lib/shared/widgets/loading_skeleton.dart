import 'package:flutter/material.dart';

import '../../core/theme/app_spacing.dart';

/// Calm placeholder loading skeleton (never fabricates fake numeric progress percentages).
class LoadingSkeleton extends StatelessWidget {
  const LoadingSkeleton({super.key, this.height = 80, this.count = 3});

  final double height;
  final int count;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (var i = 0; i < count; i++)
          Container(
            height: height,
            margin: const EdgeInsets.only(bottom: AppSpacing.md),
            decoration: BoxDecoration(
              color: Colors.grey.withValues(alpha: 0.16),
              borderRadius: BorderRadius.circular(AppSpacing.cardRadius),
            ),
          ),
      ],
    );
  }
}
