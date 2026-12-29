import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 04 — Register account with optional Guest-to-Account migration.
class RegisterScreen extends StatelessWidget {
  const RegisterScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Đăng ký tài khoản')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          const TextField(decoration: InputDecoration(labelText: 'Tên hiển thị')),
          const SizedBox(height: AppSpacing.md),
          const TextField(decoration: InputDecoration(labelText: 'Email')),
          const SizedBox(height: AppSpacing.md),
          const TextField(
            obscureText: true,
            decoration: InputDecoration(labelText: 'Mật khẩu'),
          ),
          const SizedBox(height: AppSpacing.xl),
          ElevatedButton(
            onPressed: () => context.go('/personal-info'),
            child: const Text('Tạo tài khoản'),
          ),
          const SizedBox(height: AppSpacing.sm),
          const Text(
            'Khi tạo tài khoản, dữ liệu bữa ăn ở chế độ khách sẽ được chuyển đổi an toàn '
            'và chống trùng lặp.',
          ),
        ],
      ),
    );
  }
}
