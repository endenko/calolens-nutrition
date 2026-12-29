import 'package:flutter/material.dart';

import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';

/// Portion adjustment control supporting preset percentages (25%-150%) and gram stepper.
class PortionSelector extends StatelessWidget {
  const PortionSelector({
    super.key,
    required this.weightG,
    required this.onChanged,
  });

  final double weightG;
  final ValueChanged<double> onChanged;

  static const List<int> _presets = [25, 50, 75, 100, 125, 150];

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            IconButton.filledTonal(
              onPressed: () => onChanged((weightG - 10).clamp(0, 2000)),
              icon: const Icon(Icons.remove),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xl),
              child: Text(
                '${weightG.round()} g',
                style: AppTypography.numeric(fontSize: 32, fontWeight: FontWeight.bold),
              ),
            ),
            IconButton.filledTonal(
              onPressed: () => onChanged((weightG + 10).clamp(0, 2000)),
              icon: const Icon(Icons.add),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.md),
        Wrap(
          spacing: AppSpacing.sm,
          children: [
            for (final pct in _presets)
              ActionChip(
                label: Text('$pct%'),
                onPressed: () => onChanged((weightG * pct / 100).roundToDouble()),
              ),
          ],
        ),
      ],
    );
  }
}
