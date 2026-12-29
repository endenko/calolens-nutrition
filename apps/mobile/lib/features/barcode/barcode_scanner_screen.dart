import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';
import '../../core/providers/app_providers.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/error_message.dart';

/// SCREEN 21 — Barcode Scanner wired to live Open Food Facts API
/// (`GET /api/v1/barcode/{barcode}` on Vercel or FastAPI `/barcodes/{barcode}`) with local save.
class BarcodeScannerScreen extends ConsumerStatefulWidget {
  const BarcodeScannerScreen({super.key});

  @override
  ConsumerState<BarcodeScannerScreen> createState() => _BarcodeScannerScreenState();
}

class _BarcodeScannerScreenState extends ConsumerState<BarcodeScannerScreen> {
  final TextEditingController _barcodeInput = TextEditingController();
  bool _loading = false;
  String? _error;
  Map<String, dynamic>? _product;

  @override
  void dispose() {
    _barcodeInput.dispose();
    super.dispose();
  }

  Future<void> _lookup() async {
    final code = _barcodeInput.text.trim();
    if (code.isEmpty) return;
    setState(() {
      _loading = true;
      _error = null;
      _product = null;
    });
    try {
      final api = ref.read(apiClientProvider);
      final resp = await api.get('/barcode/$code');
      final data = Map<String, dynamic>.from(resp.data as Map);
      setState(() {
        _product = data['product'] is Map
            ? Map<String, dynamic>.from(data['product'] as Map)
            : data;
      });
    } catch (_) {
      setState(
        () => _error =
            'Không tìm thấy sản phẩm hoặc mã vạch không hợp lệ (GS1). '
            'Bạn có thể thử mã mẫu 8934563138165 (Hảo Hảo) hoặc quét nhãn OCR.',
      );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _saveProduct() async {
    final p = _product;
    if (p == null) return;
    final nutr = Map<String, dynamic>.from(p['nutrients_per_100g'] as Map? ?? const {});
    final g = (p['serving_quantity_g'] as num?)?.toDouble() ?? 100.0;
    double? sc(Object? raw) {
      if (raw == null) return null;
      final n = double.tryParse(raw.toString());
      return n == null ? null : ((n * g / 100.0) * 10).round() / 10.0;
    }

    final name = (p['name'] ?? p['product_name'] ?? 'Sản phẩm mã vạch').toString();
    final now = DateTime.now();
    await LocalMealStore.instance.addMeal({
      'food_id': 'off_${p['barcode'] ?? ''}',
      'title': name,
      'meal_type': 'snack',
      'edible_weight_g': g,
      'consumed_at':
          '${now.hour.toString().padLeft(2, '0')}:${now.minute.toString().padLeft(2, '0')}',
      'totals': {
        'calories_kcal': sc(nutr['calories_kcal']),
        'protein_g': sc(nutr['protein_g']),
        'carbs_g': sc(nutr['carbs_g']),
        'fat_g': sc(nutr['fat_g']),
        'fiber_g': sc(nutr['fiber_g']),
      },
      'items': [
        {'food_id': 'off_${p['barcode'] ?? ''}', 'weight_g': g},
      ],
    });
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Đã lưu "$name" (${g.round()} g) vào nhật ký!')),
    );
  }

  @override
  Widget build(BuildContext context) {
    final nutr = _product == null
        ? null
        : Map<String, dynamic>.from(_product!['nutrients_per_100g'] as Map? ?? const {});
    final name = _product == null
        ? ''
        : (_product!['name'] ?? _product!['product_name'] ?? '').toString();
    return Scaffold(
      appBar: AppBar(title: const Text('Quét mã vạch')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          const Center(child: Icon(Icons.qr_code_2_rounded, size: 100)),
          const SizedBox(height: AppSpacing.lg),
          TextField(
            controller: _barcodeInput,
            keyboardType: TextInputType.number,
            onSubmitted: (_) => _lookup(),
            decoration: const InputDecoration(
              labelText: 'Nhập mã vạch (EAN-13 / EAN-8 / UPC-A)',
              hintText: 'VD: 8934563138165 (Hảo Hảo)',
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          ElevatedButton(
            onPressed: _loading ? null : _lookup,
            child: Text(_loading ? 'Đang tra cứu...' : 'Tra cứu sản phẩm'),
          ),
          if (_error != null) ...[
            const SizedBox(height: AppSpacing.md),
            ErrorMessage(message: _error!, onRetry: _lookup),
          ],
          if (_product != null && nutr != null) ...[
            const SizedBox(height: AppSpacing.md),
            Card(
              color: AppColors.lightMint,
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(name, style: Theme.of(context).textTheme.titleMedium),
                    if (_product!['brand'] != null) Text('Thương hiệu: ${_product!['brand']}'),
                    const SizedBox(height: 6),
                    Text(
                      '100g: ${nutr['calories_kcal'] ?? '—'} kcal · '
                      'Đạm ${nutr['protein_g'] ?? '—'}g · '
                      'Carb ${nutr['carbs_g'] ?? '—'}g · '
                      'Béo ${nutr['fat_g'] ?? '—'}g',
                    ),
                    Text('Nguồn: ${_product!['data_source'] ?? 'open_food_facts'}'),
                    const SizedBox(height: AppSpacing.md),
                    FilledButton(
                      onPressed: _saveProduct,
                      child: const Text('Lưu vào nhật ký'),
                    ),
                  ],
                ),
              ),
            ),
          ],
          const SizedBox(height: AppSpacing.xl),
          OutlinedButton(
            onPressed: () => context.push('/ocr'),
            child: const Text('Quét nhãn dinh dưỡng OCR'),
          ),
        ],
      ),
    );
  }
}
