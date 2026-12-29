import 'package:flutter/material.dart';

import '../../core/constants/app_colors.dart';

/// Prominent circular camera shutter / scan action button.
class CameraCaptureButton extends StatelessWidget {
  const CameraCaptureButton({
    super.key,
    required this.onPressed,
    this.size = 72,
  });

  final VoidCallback onPressed;
  final double size;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      label: 'Chụp ảnh phân tích món ăn',
      child: InkWell(
        customBorder: const CircleBorder(),
        onTap: onPressed,
        child: Container(
          width: size,
          height: size,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: Colors.white,
            border: Border.all(color: const Color(0xFFC5F267), width: 4),
            boxShadow: const [
              BoxShadow(
                color: Color(0x33174936),
                blurRadius: 10,
                offset: Offset(0, 4),
              ),
            ],
          ),
          child: const Icon(Icons.camera_alt_rounded, color: AppColors.deepForest, size: 28),
        ),
      ),
    );
  }
}
