import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants/app_colors.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/storage/offline_food_catalog.dart';
import '../../core/theme/app_spacing.dart';

/// SCREEN 29 — Deterministic Nutrition Assistant backed strictly by local logs & 170 foods.
class AiNutritionAssistantScreen extends ConsumerStatefulWidget {
  const AiNutritionAssistantScreen({super.key});

  @override
  ConsumerState<AiNutritionAssistantScreen> createState() => _AiNutritionAssistantScreenState();
}

class _AiNutritionAssistantScreenState extends ConsumerState<AiNutritionAssistantScreen> {
  final TextEditingController _input = TextEditingController();
  final List<({String role, String text})> _messages = [];
  bool _loading = false;

  static const List<String> _prompts = [
    'Hôm nay tôi đã ăn bao nhiêu protein?',
    'Món giàu đạm ít calo?',
    'Món nào nhiều năng lượng nhất?',
    'Bao nhiêu calo trong bún đậu?',
  ];

  @override
  void dispose() {
    _input.dispose();
    super.dispose();
  }

  Future<void> _ask(String question) async {
    final trimmed = question.trim();
    if (trimmed.isEmpty) return;
    _input.clear();
    setState(() {
      _messages.add((role: 'user', text: trimmed));
      _loading = true;
    });
    await OfflineFoodCatalog.instance.ensureLoaded();
    final meals = await LocalMealStore.instance.loadMeals();
    final lower = trimmed.toLowerCase();
    String answer;

    if (lower.contains('protein') || lower.contains('đạm')) {
      if (lower.contains('hôm nay') || lower.contains('tôi')) {
        final totalP = meals.fold<double>(
          0,
          (acc, m) =>
              acc +
              (double.tryParse('${(m['totals'] as Map?)?['protein_g'] ?? 0}') ?? 0),
        );
        answer = meals.isEmpty
            ? 'Hôm nay bạn chưa ghi nhận bữa ăn nào trên máy.'
            : 'Hôm nay bạn đã nạp khoảng ${totalP.toStringAsFixed(1)} g đạm '
                'từ ${meals.length} bữa ăn đã lưu (dữ liệu thực tế, không bịa AI).';
      } else {
        final ranked = OfflineFoodCatalog.instance.foods
            .where((f) {
              final n = f['nutrients_per_100g'] as Map?;
              return (num.tryParse('${n?['calories_kcal']}') ?? 0) >= 40 &&
                  n?['protein_g'] != null;
            })
            .map((f) {
              final n = f['nutrients_per_100g'] as Map;
              final ratio = (double.parse('${n['protein_g']}') /
                      double.parse('${n['calories_kcal']}')) *
                  100;
              return (f['name_vi'].toString(), ratio);
            })
            .toList()
          ..sort((a, b) => b.$2.compareTo(a.$2));
        answer = 'Top món giàu đạm / 100 kcal:\n'
            '${ranked.take(5).map((e) => '• ${e.$1}: ${e.$2.toStringAsFixed(1)} g').join('\n')}';
      }
    } else if (lower.contains('nhiều năng lượng') || lower.contains('cao nhất')) {
      if (meals.isEmpty) {
        answer = 'Chưa có bữa ăn nào hôm nay để so sánh.';
      } else {
        final sorted = List<Map<String, dynamic>>.from(meals)
          ..sort((a, b) {
            final ka =
                double.tryParse('${(a['totals'] as Map?)?['calories_kcal'] ?? 0}') ?? 0;
            final kb =
                double.tryParse('${(b['totals'] as Map?)?['calories_kcal'] ?? 0}') ?? 0;
            return kb.compareTo(ka);
          });
        final top = sorted.first;
        final tk = (top['totals'] as Map?)?['calories_kcal'] ?? '—';
        answer = 'Món nhiều năng lượng nhất hôm nay: ${top['title']} (≈ $tk kcal).';
      }
    } else {
      final clean = trimmed
          .replaceAll(
            RegExp(r'bao nhiêu calo( trong| của)?|calo|\?', caseSensitive: false),
            '',
          )
          .trim();
      final hits = OfflineFoodCatalog.instance.search(clean.isEmpty ? trimmed : clean, limit: 3);
      if (hits.isNotEmpty) {
        final f = hits.first;
        final n = f['nutrients_per_100g'] as Map;
        answer = '${f['name_vi']}: ${n['calories_kcal'] ?? '—'} kcal / 100g '
            '(Đạm ${n['protein_g'] ?? '—'}g · Carb ${n['carbs_g'] ?? '—'}g · '
            'Béo ${n['fat_g'] ?? '—'}g).';
      } else {
        answer = 'Không tìm thấy món khớp "$trimmed" trong 170 món đã tích hợp.';
      }
    }

    if (!mounted) return;
    setState(() {
      _messages.add((role: 'assistant', text: answer));
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Trợ lý dinh dưỡng (Offline)')),
      body: Column(
        children: [
          Expanded(
            child: ListView(
              padding: const EdgeInsets.all(AppSpacing.lg),
              children: [
                const Card(
                  child: Padding(
                    padding: EdgeInsets.all(AppSpacing.lg),
                    child: Text(
                      'Trả lời trực tiếp từ nhật ký đã lưu trên máy & catalog 170 món Việt '
                      '(không bịa AI, mang tính tham khảo phi y tế).',
                    ),
                  ),
                ),
                const SizedBox(height: AppSpacing.md),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    for (final p in _prompts)
                      ActionChip(label: Text(p), onPressed: () => _ask(p)),
                  ],
                ),
                const SizedBox(height: AppSpacing.lg),
                for (final msg in _messages)
                  Align(
                    alignment: msg.role == 'user' ? Alignment.centerRight : Alignment.centerLeft,
                    child: Container(
                      margin: const EdgeInsets.only(bottom: AppSpacing.sm),
                      padding: const EdgeInsets.all(AppSpacing.md),
                      decoration: BoxDecoration(
                        color: msg.role == 'user' ? AppColors.deepForest : AppColors.lightMint,
                        borderRadius: BorderRadius.circular(AppSpacing.cardRadius),
                      ),
                      child: Text(
                        msg.text,
                        style: TextStyle(
                          color: msg.role == 'user' ? Colors.white : AppColors.textPrimary,
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _input,
                      onSubmitted: _ask,
                      decoration: const InputDecoration(hintText: 'Hỏi VD: Bao nhiêu calo trong bún đậu?'),
                    ),
                  ),
                  const SizedBox(width: AppSpacing.sm),
                  IconButton.filled(
                    onPressed: _loading ? null : () => _ask(_input.text),
                    icon: const Icon(Icons.send),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
