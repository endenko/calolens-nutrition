import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 10 — Image Editor (crop, rotate, retake before AI analysis).
class ImageEditorScreen extends StatelessWidget {
  const ImageEditorScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Chỉnh sửa ảnh')),
      body: Padding(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        child: Column(
          children: [
            const Expanded(
              child: Center(child: Icon(Icons.crop_rotate, size: 96)),
            ),
            ElevatedButton(
              onPressed: () => context.push('/processing'),
              child: const Text('Phân tích ảnh'),
            ),
          ],
        ),
      ),
    );
  }
}
