import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/empty_state.dart';

/// SCREEN 16 — Nutrition Summary before final meal confirmation.
class NutritionSummaryScreen extends StatelessWidget {
  const NutritionSummaryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Tóm tắt dinh dưỡng')),
      body: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          children: [
            const Expanded(
              child: EmptyState(
                icon: Icons.calculate_outlined,
                title: 'Tính toán bằng Decimal Engine',
                message:
                    'Mọi giá trị năng lượng & macro sẽ lấy trực tiếp từ kết quả tính toán '
                    'backend sau khi bạn chọn hoặc quét món ăn.',
              ),
            ),
            ElevatedButton(
              onPressed: () => context.push('/confirm-meal'),
              child: const Text('Tiếp tục xác nhận bữa ăn'),
            ),
          ],
        ),
      ),
    );
  }
}
