import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 05 — Optional Personal Information (users can skip freely).
class PersonalInfoScreen extends StatelessWidget {
  const PersonalInfoScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Thông tin cá nhân'),
        actions: [
          TextButton(onPressed: () => context.go('/home'), child: const Text('Bỏ qua')),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          const Text('Mọi thông tin đều tùy chọn. Bạn có thể quét món ăn ngay mà không cần điền.'),
          const SizedBox(height: AppSpacing.lg),
          const TextField(decoration: InputDecoration(labelText: 'Tên hiển thị')),
          const SizedBox(height: AppSpacing.md),
          const TextField(decoration: InputDecoration(labelText: 'Tuổi')),
          const SizedBox(height: AppSpacing.md),
          const TextField(decoration: InputDecoration(labelText: 'Chiều cao (cm)')),
          const SizedBox(height: AppSpacing.md),
          const TextField(decoration: InputDecoration(labelText: 'Cân nặng (kg)')),
          const SizedBox(height: AppSpacing.xl),
          ElevatedButton(
            onPressed: () => context.push('/preferences'),
            child: const Text('Tiếp tục'),
          ),
        ],
      ),
    );
  }
}
