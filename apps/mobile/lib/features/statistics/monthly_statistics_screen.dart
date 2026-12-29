import 'package:flutter/material.dart';

import '../../shared/widgets/empty_state.dart';

/// SCREEN 27 — Monthly Statistics.
class MonthlyStatisticsScreen extends StatelessWidget {
  const MonthlyStatisticsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Thống kê tháng')),
      body: const EmptyState(
        icon: Icons.bar_chart_outlined,
        title: 'Chưa có đủ dữ liệu tháng',
        message: 'Các chỉ số trung bình chỉ được tính trên những ngày đã ghi nhận bữa ăn.',
      ),
    );
  }
}
