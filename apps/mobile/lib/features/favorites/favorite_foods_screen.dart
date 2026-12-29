import 'package:flutter/material.dart';

import '../../shared/widgets/empty_state.dart';

/// SCREEN 24 — Favorite Foods.
class FavoriteFoodsScreen extends StatelessWidget {
  const FavoriteFoodsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Món ăn yêu thích')),
      body: const EmptyState(
        icon: Icons.favorite_border,
        title: 'Chưa có món yêu thích',
        message: 'Lưu các món thường ăn để ghi nhật ký nhanh hơn.',
      ),
    );
  }
}
