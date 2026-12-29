import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/empty_state.dart';
import '../../shared/widgets/food_detection_overlay.dart';

/// SCREEN 12 — Food Detection Result (never shows fabricated calories when no scan result exists).
class FoodDetectionResultScreen extends StatelessWidget {
  const FoodDetectionResultScreen({super.key, this.detectedLabels = const []});

  final List<String> detectedLabels;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Kết quả quét')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.lg),
        children: [
          FoodDetectionOverlay(labels: detectedLabels),
          const SizedBox(height: AppSpacing.lg),
          if (detectedLabels.isEmpty)
            EmptyState(
              icon: Icons.info_outline,
              title: 'Chưa có kết quả từ AI backend',
              message:
                  'Hãy cấu hình AI provider trên backend để nhận diện thật, '
                  'hoặc tìm kiếm/nhập món thủ công.',
              actionLabel: 'Tìm món thủ công',
              onAction: () => context.push('/search'),
            ),
          const SizedBox(height: AppSpacing.md),
          ElevatedButton(
            onPressed: () => context.push('/portion-adjust'),
            child: const Text('Chỉnh khẩu phần'),
          ),
          const SizedBox(height: AppSpacing.sm),
          OutlinedButton(
            onPressed: () => context.push('/clarify'),
            child: const Text('Trả lời câu hỏi làm rõ'),
          ),
        ],
      ),
    );
  }
}
