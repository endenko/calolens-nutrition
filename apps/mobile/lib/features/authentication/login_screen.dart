import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 03 — Login (Supabase Auth email/password, Google, Apple, Guest fallback).
class LoginScreen extends StatelessWidget {
  const LoginScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Đăng nhập')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          const TextField(decoration: InputDecoration(labelText: 'Email')),
          const SizedBox(height: AppSpacing.md),
          const TextField(
            obscureText: true,
            decoration: InputDecoration(labelText: 'Mật khẩu'),
          ),
          const SizedBox(height: AppSpacing.xl),
          ElevatedButton(
            onPressed: () => context.go('/home'),
            child: const Text('Đăng nhập'),
          ),
          const SizedBox(height: AppSpacing.md),
          OutlinedButton.icon(
            onPressed: () => context.go('/home'),
            icon: const Icon(Icons.login),
            label: const Text('Tiếp tục với Google'),
          ),
          TextButton(
            onPressed: () => context.push('/register'),
            child: const Text('Chưa có tài khoản? Đăng ký'),
          ),
          TextButton(
            onPressed: () => context.go('/home'),
            child: const Text('Dùng ở chế độ khách (lưu SQLite)'),
          ),
        ],
      ),
    );
  }
}
