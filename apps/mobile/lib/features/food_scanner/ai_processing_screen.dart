import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 11 — AI Processing Screen showing real stage labels (NO fake progress percentages).
class AiProcessingScreen extends StatelessWidget {
  const AiProcessingScreen({super.key});

  static const List<String> _stages = [
    'Đang kiểm tra chất lượng hình ảnh',
    'Đang phát hiện món ăn',
    'Đang phân tích thành phần',
    'Đang ước lượng khẩu phần',
    'Đang tra cứu dữ liệu dinh dưỡng',
    'Đang tính toán lượng calo',
    'Đang chuẩn bị kết quả',
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Đang phân tích')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          const Center(child: CircularProgressIndicator()),
          const SizedBox(height: AppSpacing.xl),
          for (final stage in _stages)
            ListTile(
              leading: const Icon(Icons.radio_button_unchecked),
              title: Text(stage),
            ),
          const SizedBox(height: AppSpacing.lg),
          ElevatedButton(
            onPressed: () => context.push('/result'),
            child: const Text('Xem màn hình kết quả'),
          ),
          TextButton(
            onPressed: () => context.push('/search'),
            child: const Text('Tiếp tục nhập thủ công'),
          ),
        ],
      ),
    );
  }
}
