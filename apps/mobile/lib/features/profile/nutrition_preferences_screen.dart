import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 06 — Nutrition Preferences (dietary style, allergies, neutral diary mode).
class NutritionPreferencesScreen extends StatefulWidget {
  const NutritionPreferencesScreen({super.key});

  @override
  State<NutritionPreferencesScreen> createState() => _NutritionPreferencesScreenState();
}

class _NutritionPreferencesScreenState extends State<NutritionPreferencesScreen> {
  bool _vegetarian = false;
  bool _neutralDiaryMode = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Sở thích dinh dưỡng')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          SwitchListTile(
            title: const Text('Chế độ ăn chay'),
            value: _vegetarian,
            onChanged: (v) => setState(() => _vegetarian = v),
          ),
          SwitchListTile(
            title: const Text('Chế độ nhật ký trung lập (ẩn mục tiêu calo)'),
            value: _neutralDiaryMode,
            onChanged: (v) => setState(() => _neutralDiaryMode = v),
          ),
          const SizedBox(height: AppSpacing.xl),
          ElevatedButton(
            onPressed: () => context.go('/home'),
            child: const Text('Hoàn tất'),
          ),
        ],
      ),
    );
  }
}
