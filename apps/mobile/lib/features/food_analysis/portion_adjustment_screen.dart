import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/portion_selector.dart';

/// SCREEN 14 — Portion Adjustment (all 10 measurement units + inline clarification).
class PortionAdjustmentScreen extends StatefulWidget {
  const PortionAdjustmentScreen({super.key});

  @override
  State<PortionAdjustmentScreen> createState() => _PortionAdjustmentScreenState();
}

class _PortionAdjustmentScreenState extends State<PortionAdjustmentScreen> {
  static const List<String> _units = [
    'g',
    'kg',
    'ml',
    'bowl',
    'plate',
    'cup',
    'spoon',
    'piece',
    'slice',
    'package',
  ];

  double _weightG = 150;
  String _selectedUnit = 'g';
  String _oilAnswer = 'Chưa rõ';

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Chỉnh khẩu phần')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          PortionSelector(
            weightG: _weightG,
            onChanged: (v) => setState(() => _weightG = v),
          ),
          const SizedBox(height: AppSpacing.lg),
          const Text('Đơn vị khẩu phần', style: TextStyle(fontWeight: FontWeight.bold)),
          const SizedBox(height: AppSpacing.sm),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final u in _units)
                ChoiceChip(
                  label: Text(u),
                  selected: _selectedUnit == u,
                  onSelected: (_) => setState(() => _selectedUnit = u),
                ),
            ],
          ),
          const SizedBox(height: AppSpacing.xl),
          Container(
            padding: const EdgeInsets.all(AppSpacing.lg),
            decoration: BoxDecoration(
              color: AppColors.lightMint,
              borderRadius: BorderRadius.circular(AppSpacing.cardRadius),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Có thêm dầu không?',
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: AppSpacing.sm),
                Wrap(
                  spacing: 8,
                  children: [
                    for (final opt in ['Không', '1 thìa nhỏ', 'Chưa rõ'])
                      ChoiceChip(
                        label: Text(opt),
                        selected: _oilAnswer == opt,
                        onSelected: (_) => setState(() => _oilAnswer = opt),
                      ),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(height: AppSpacing.xxl),
          ElevatedButton(
            onPressed: () => context.push('/nutrition-summary'),
            child: const Text('Cập nhật'),
          ),
        ],
      ),
    );
  }
}
