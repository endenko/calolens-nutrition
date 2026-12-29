import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

/// SCREEN 30 — Personal Profile.
class PersonalProfileScreen extends StatelessWidget {
  const PersonalProfileScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Cá nhân')),
      body: ListView(
        children: [
          ListTile(
            leading: const Icon(Icons.favorite_outline),
            title: const Text('Món ăn yêu thích'),
            onTap: () => context.push('/favorites'),
          ),
          ListTile(
            leading: const Icon(Icons.menu_book_outlined),
            title: const Text('Công thức cá nhân'),
            onTap: () => context.push('/recipes'),
          ),
          ListTile(
            leading: const Icon(Icons.compare_outlined),
            title: const Text('So sánh trước & sau ăn'),
            onTap: () => context.push('/before-after'),
          ),
          ListTile(
            leading: const Icon(Icons.privacy_tip_outlined),
            title: const Text('Quyền riêng tư & Cài đặt'),
            onTap: () => context.push('/settings/privacy'),
          ),
          ListTile(
            leading: const Icon(Icons.download_outlined),
            title: const Text('Xuất dữ liệu & Quản lý tài khoản'),
            onTap: () => context.push('/settings/account'),
          ),
        ],
      ),
    );
  }
}
