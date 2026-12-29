import 'package:flutter/material.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 25 — Before & After Meal Comparison Scanner.
class BeforeAfterScannerScreen extends StatelessWidget {
  const BeforeAfterScannerScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('So sánh trước & sau ăn')),
      body: Padding(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: const [
            Text(
              'Chụp một ảnh trước khi ăn và một ảnh sau khi ăn. Ứng dụng sẽ ước tính phần đã dùng, '
              'trừ xương/vỏ không ăn được và luôn yêu cầu xác nhận khi độ tin cậy thấp.',
            ),
            SizedBox(height: AppSpacing.xl),
            Card(child: ListTile(leading: Icon(Icons.looks_one), title: Text('Ảnh trước ăn'))),
            Card(child: ListTile(leading: Icon(Icons.looks_two), title: Text('Ảnh sau ăn'))),
          ],
        ),
      ),
    );
  }
}
