import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_spacing.dart';

/// SCREEN 15 — AI Clarification Questions (skippable, reduces estimation uncertainty).
class AiClarificationScreen extends StatefulWidget {
  const AiClarificationScreen({super.key});

  @override
  State<AiClarificationScreen> createState() => _AiClarificationScreenState();
}

class _AiClarificationScreenState extends State<AiClarificationScreen> {
  String _ricePortion = 'Bình thường';

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Làm rõ khẩu phần'),
        actions: [
          TextButton(
            onPressed: () => context.push('/nutrition-summary'),
            child: const Text('Bỏ qua'),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          Text(
            'Phần cơm của bạn là ít, bình thường hay nhiều?',
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: AppSpacing.md),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final opt in ['Ít cơm', 'Bình thường', 'Nhiều cơm', 'Không chắc'])
                ChoiceChip(
                  label: Text(opt),
                  selected: _ricePortion == opt,
                  onSelected: (_) => setState(() => _ricePortion = opt),
                ),
            ],
          ),
          const SizedBox(height: AppSpacing.xxl),
          ElevatedButton(
            onPressed: () => context.push('/nutrition-summary'),
            child: const Text('Áp dụng & tính lại'),
          ),
        ],
      ),
    );
  }
}
