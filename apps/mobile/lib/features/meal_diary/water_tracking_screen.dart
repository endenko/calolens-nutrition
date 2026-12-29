import 'package:flutter/material.dart';

import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';

/// SCREEN 28 — Water Tracking with configurable quick-add amounts.
class WaterTrackingScreen extends StatefulWidget {
  const WaterTrackingScreen({super.key});

  @override
  State<WaterTrackingScreen> createState() => _WaterTrackingScreenState();
}

class _WaterTrackingScreenState extends State<WaterTrackingScreen> {
  int _totalMl = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Theo dõi uống nước')),
      body: Padding(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        child: Column(
          children: [
            Text(
              '$_totalMl ml',
              style: AppTypography.numeric(fontSize: 40, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: AppSpacing.xl),
            Wrap(
              spacing: 12,
              children: [
                for (final ml in [150, 250, 350, 500])
                  ElevatedButton(
                    onPressed: () => setState(() => _totalMl += ml),
                    child: Text('+$ml ml'),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
