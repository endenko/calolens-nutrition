import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../shared/widgets/empty_state.dart';

/// SCREEN 09 — Gallery Selection (reads only the photo explicitly picked by the user).
class GallerySelectionScreen extends StatelessWidget {
  const GallerySelectionScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Chọn ảnh bữa ăn')),
      body: EmptyState(
        icon: Icons.photo_outlined,
        title: 'Chỉ xử lý ảnh bạn chọn',
        message: 'CaloLens không tải lên toàn bộ thư viện ảnh trên thiết bị.',
        actionLabel: 'Chỉnh sửa ảnh đã chọn',
        onAction: () => context.push('/image-editor'),
      ),
    );
  }
}
