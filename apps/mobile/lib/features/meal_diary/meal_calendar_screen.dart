import 'package:flutter/material.dart';

import '../../shared/widgets/empty_state.dart';

/// SCREEN 19 — Meal Calendar distinguishing recorded vs unrecorded days.
class MealCalendarScreen extends StatelessWidget {
  const MealCalendarScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Lịch bữa ăn')),
      body: const EmptyState(
        icon: Icons.calendar_today_outlined,
        title: 'Chưa có lịch sử bữa ăn',
        message: 'Ngày chưa ghi nhận sẽ được tách riêng khỏi ngày 0 kcal.',
      ),
    );
  }
}
