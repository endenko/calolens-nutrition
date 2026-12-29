import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/constants/app_colors.dart';
import '../../core/providers/app_providers.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/error_message.dart';

/// SCREEN 22 — Nutrition Label OCR wired to live `POST /api/v1/nutrition/ocr-parse`.
class NutritionLabelOcrScreen extends ConsumerStatefulWidget {
  const NutritionLabelOcrScreen({super.key});

  @override
  ConsumerState<NutritionLabelOcrScreen> createState() => _NutritionLabelOcrScreenState();
}

class _NutritionLabelOcrScreenState extends ConsumerState<NutritionLabelOcrScreen> {
  final TextEditingController _ocrInput = TextEditingController();
  final TextEditingController _servingsInput = TextEditingController(text: '1');
  bool _loading = false;
  String? _error;
  Map<String, dynamic>? _result;

  @override
  void dispose() {
    _ocrInput.dispose();
    _servingsInput.dispose();
    super.dispose();
  }

  Future<void> _parseLabel() async {
    if (_ocrInput.text.trim().isEmpty) return;
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final api = ref.read(apiClientProvider);
      final resp = await api.post(
        '/nutrition/ocr-parse',
        data: {'raw_text': _ocrInput.text},
      );
      setState(() => _result = Map<String, dynamic>.from(resp.data as Map));
    } catch (e) {
      setState(() => _error = 'Không thể phân tích nhãn dinh dưỡng: $e');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _saveParsed() async {
    final r = _result;
    if (r == null) return;
    final srv = double.tryParse(_servingsInput.text) ?? 1.0;
    double? sc(Object? raw) {
      if (raw == null) return null;
      final n = double.tryParse(raw.toString());
      return n == null ? null : ((n * srv) * 10).round() / 10.0;
    }

    final now = DateTime.now();
    await LocalMealStore.instance.addMeal({
      'food_id': 'ocr_${now.millisecondsSinceEpoch}',
      'title': 'Nhãn dinh dưỡng OCR',
      'meal_type': 'snack',
      'edible_weight_g': (r['serving_size_g'] as num?)?.toDouble() ?? 100.0,
      'consumed_at':
          '${now.hour.toString().padLeft(2, '0')}:${now.minute.toString().padLeft(2, '0')}',
      'totals': {
        'calories_kcal': sc(r['calories_kcal']),
        'protein_g': sc(r['protein_g']),
        'carbs_g': sc(r['carbs_g']),
        'fat_g': sc(r['fat_g']),
        'fiber_g': sc(r['fiber_g']),
      },
      'items': const [],
    });
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Đã lưu nhãn OCR vào nhật ký cục bộ!')),
    );
  }

  @override
  Widget build(BuildContext context) {
    final r = _result;
    final warnings =
        r == null ? const <String>[] : List<String>.from(r['warnings'] as List? ?? const []);
    final srv = double.tryParse(_servingsInput.text) ?? 1.0;
    final kcalRaw = r?['calories_kcal'];
    final kcalNum = kcalRaw == null ? null : double.tryParse(kcalRaw.toString());

    return Scaffold(
      appBar: AppBar(title: const Text('Quét nhãn dinh dưỡng')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          const Text(
            'Hỗ trợ nhãn tiếng Việt và tiếng Anh (tự đổi kJ → kcal, muối → natri). '
            'Giá trị thiếu giữ nguyên null.',
          ),
          const SizedBox(height: AppSpacing.lg),
          TextField(
            controller: _ocrInput,
            maxLines: 6,
            decoration: const InputDecoration(
              labelText: 'Văn bản nhãn dinh dưỡng',
              hintText: 'VD: Energy: 1420 kJ\nProtein: 7.8 g\nSalt: 3.8 g',
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          TextField(
            controller: _servingsInput,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Số khẩu phần đã dùng'),
          ),
          const SizedBox(height: AppSpacing.lg),
          ElevatedButton(
            onPressed: _loading ? null : _parseLabel,
            child: Text(_loading ? 'Đang phân tích...' : 'Phân tích bảng dinh dưỡng'),
          ),
          if (_error != null) ...[
            const SizedBox(height: AppSpacing.md),
            ErrorMessage(message: _error!, onRetry: _parseLabel),
          ],
          if (r != null) ...[
            const SizedBox(height: AppSpacing.lg),
            Card(
              color: AppColors.lightMint,
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Cơ sở tính: ${r['basis_unit']}'),
                    Text('Năng lượng nhãn: ${kcalNum ?? 'Chưa rõ'} kcal'),
                    Text(
                      'Khẩu phần đã dùng (×$srv): '
                      '${kcalNum == null ? 'Chưa rõ' : (kcalNum * srv).toStringAsFixed(1)} kcal',
                    ),
                    Text(
                      'Đạm: ${r['protein_g'] ?? '—'} g · Carb: ${r['carbs_g'] ?? '—'} g · '
                      'Béo: ${r['fat_g'] ?? '—'} g · Natri: ${r['sodium_mg'] ?? '—'} mg',
                    ),
                    for (final w in warnings)
                      Padding(
                        padding: const EdgeInsets.only(top: 6),
                        child: Text('⚠ $w', style: const TextStyle(color: AppColors.error)),
                      ),
                    const SizedBox(height: AppSpacing.md),
                    FilledButton(
                      onPressed: _saveParsed,
                      child: const Text('Lưu vào nhật ký'),
                    ),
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
