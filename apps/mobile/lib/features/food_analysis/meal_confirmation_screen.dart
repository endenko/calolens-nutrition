import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 17 — Meal Confirmation (unconfirmed scans are NEVER saved into meals diary).
class MealConfirmationScreen extends StatelessWidget {
  const MealConfirmationScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Xác nhận lưu nhật ký')),
      body: Padding(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text(
              'Chỉ sau khi bạn xác nhận, bữa ăn mới được lưu vào nhật ký chính thức kèm bản sao '
              'dinh dưỡng (nutrition snapshot).',
            ),
            const Spacer(),
            ElevatedButton(
              onPressed: () => context.go('/diary'),
              child: const Text('Lưu vào nhật ký'),
            ),
            const SizedBox(height: AppSpacing.sm),
            TextButton(
              onPressed: () => context.go('/home'),
              child: const Text('Hủy kết quả'),
            ),
          ],
        ),
      ),
    );
  }
}
