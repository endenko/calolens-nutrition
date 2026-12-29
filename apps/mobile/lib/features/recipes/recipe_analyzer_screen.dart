import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants/app_colors.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/storage/offline_food_catalog.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/error_message.dart';

/// SCREEN 23 — Offline-first Recipe Analyzer using bundled 170 Vietnamese foods.
class RecipeAnalyzerScreen extends ConsumerStatefulWidget {
  const RecipeAnalyzerScreen({super.key});

  @override
  ConsumerState<RecipeAnalyzerScreen> createState() => _RecipeAnalyzerScreenState();
}

class _RecipeAnalyzerScreenState extends ConsumerState<RecipeAnalyzerScreen> {
  final TextEditingController _name = TextEditingController();
  final TextEditingController _servings = TextEditingController(text: '3');
  final TextEditingController _foodId = TextEditingController(text: 'vn_ga_nuong');
  final TextEditingController _weightG = TextEditingController(text: '300');
  bool _loading = false;
  String? _error;
  Map<String, dynamic>? _saved;

  @override
  void dispose() {
    _name.dispose();
    _servings.dispose();
    _foodId.dispose();
    _weightG.dispose();
    super.dispose();
  }

  Future<void> _saveRecipe() async {
    final recipeName = _name.text.trim();
    if (recipeName.isEmpty) return;
    setState(() {
      _loading = true;
      _error = null;
    });
    await OfflineFoodCatalog.instance.ensureLoaded();
    final srv = (double.tryParse(_servings.text.trim()) ?? 1).clamp(1, 20);
    final totalG = (double.tryParse(_weightG.text.trim()) ?? 0).clamp(0, 10000);
    final key = _foodId.text.trim();
    final matches = OfflineFoodCatalog.instance.foods.where((f) => f['food_id'] == key).toList();
    if (matches.isEmpty) {
      setState(() {
        _error = 'Không tìm thấy mã món "$key" trong 170 món đã đóng gói.';
        _loading = false;
      });
      return;
    }
    final perG = totalG / srv;
    final perServing = OfflineFoodCatalog.scaleNutrients(matches.first, perG);
    final now = DateTime.now();
    await LocalMealStore.instance.addMeal({
      'food_id': 'recipe_${now.millisecondsSinceEpoch}',
      'title': '$recipeName (1/${srv.round()} phần)',
      'meal_type': 'lunch',
      'edible_weight_g': perG.roundToDouble(),
      'consumed_at':
          '${now.hour.toString().padLeft(2, '0')}:${now.minute.toString().padLeft(2, '0')}',
      'totals': perServing,
      'items': [
        {'food_id': key, 'weight_g': perG.roundToDouble()},
      ],
    });
    if (!mounted) return;
    setState(() {
      _saved = {
        'name': recipeName,
        'per_serving_nutrients': perServing,
        'per_g': perG.round(),
      };
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final perServing = _saved == null
        ? null
        : Map<String, dynamic>.from(_saved!['per_serving_nutrients'] as Map? ?? const {});
    return Scaffold(
      appBar: AppBar(title: const Text('Phân tích công thức')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          TextField(controller: _name, decoration: const InputDecoration(labelText: 'Tên món ăn')),
          const SizedBox(height: AppSpacing.md),
          TextField(
            controller: _servings,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Số khẩu phần'),
          ),
          const SizedBox(height: AppSpacing.md),
          TextField(
            controller: _foodId,
            decoration: const InputDecoration(labelText: 'Mã nguyên liệu (food_id)'),
          ),
          const SizedBox(height: AppSpacing.md),
          TextField(
            controller: _weightG,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Khối lượng nguyên liệu (g)'),
          ),
          const SizedBox(height: AppSpacing.lg),
          ElevatedButton(
            onPressed: _loading ? null : _saveRecipe,
            child: Text(_loading ? 'Đang tính...' : 'Tính dinh dưỡng mỗi phần'),
          ),
          if (_error != null) ...[
            const SizedBox(height: AppSpacing.md),
            ErrorMessage(message: _error!, onRetry: _saveRecipe),
          ],
          if (perServing != null) ...[
            const SizedBox(height: AppSpacing.lg),
            Card(
              color: AppColors.lightMint,
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Mỗi khẩu phần (${_saved!['name']}):'),
                    Text('Năng lượng: ${perServing['calories_kcal'] ?? 'Chưa rõ'} kcal'),
                    Text('Đạm: ${perServing['protein_g'] ?? 'Chưa rõ'} g'),
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}
