import 'package:flutter/material.dart';

import 'empty_state.dart';

/// Renders the daily meal timeline grouped by breakfast, lunch, dinner, and snack.
class MealTimeline extends StatelessWidget {
  const MealTimeline({
    super.key,
    required this.children,
  });

  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    if (children.isEmpty) {
      return const EmptyState(
        icon: Icons.no_meals_outlined,
        title: 'Chưa có bữa ăn nào',
        message: 'Chụp ảnh món ăn hoặc nhập thủ công để bắt đầu nhật ký hôm nay.',
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: children,
    );
  }
}
