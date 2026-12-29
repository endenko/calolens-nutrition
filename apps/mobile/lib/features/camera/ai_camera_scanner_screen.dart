import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/camera_capture_button.dart';

/// SCREEN 08 — AI Camera Scanner supporting all 10 scan modes (Section 5.2).
class AiCameraScannerScreen extends StatefulWidget {
  const AiCameraScannerScreen({super.key});

  @override
  State<AiCameraScannerScreen> createState() => _AiCameraScannerScreenState();
}

class _AiCameraScannerScreenState extends State<AiCameraScannerScreen> {
  static const List<String> _modes = [
    'Món ăn',
    'Nhiều món',
    'Món Việt',
    'Mã vạch',
    'Nhãn OCR',
    'Trước/Sau',
    'Thủ công',
    'Công thức',
    'Đồ uống',
    'Nhiều góc',
  ];
  int _modeIndex = 0;
  bool _isFrontCamera = false;
  String _flashMode = 'auto';

  void _cycleFlash() {
    setState(() {
      _flashMode = switch (_flashMode) {
        'auto' => 'on',
        'on' => 'off',
        _ => 'auto',
      };
    });
  }

  void _showCaptureTips() {
    showModalBottomSheet<void>(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(AppSpacing.bottomSheetRadius)),
      ),
      builder: (_) => const Padding(
        padding: EdgeInsets.all(AppSpacing.xxl),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Hướng dẫn chụp ảnh rõ nét',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            SizedBox(height: AppSpacing.md),
            Text('• Đặt toàn bộ đĩa thức ăn vào khung hình.'),
            Text('• Chụp từ trên xuống để nhận diện rõ từng món.'),
            Text('• Chụp thêm góc nghiêng 45° để hỗ trợ ước lượng khẩu phần.'),
            Text('• Tránh ngược sáng mạnh hoặc bóng tay che món ăn.'),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final flashIcon = switch (_flashMode) {
      'on' => Icons.flash_on,
      'off' => Icons.flash_off,
      _ => Icons.flash_auto,
    };
    return Scaffold(
      backgroundColor: Colors.black,
      body: SafeArea(
        child: Column(
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                IconButton(
                  tooltip: 'Đóng camera',
                  icon: const Icon(Icons.close, color: Colors.white),
                  onPressed: () => context.pop(),
                ),
                Text(
                  _isFrontCamera ? 'Quét ảnh AI (Trước)' : 'Quét ảnh AI',
                  style: const TextStyle(color: Colors.white),
                ),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    IconButton(
                      tooltip: 'Chế độ đèn flash: $_flashMode',
                      icon: Icon(flashIcon, color: Colors.white),
                      onPressed: _cycleFlash,
                    ),
                    IconButton(
                      tooltip: 'Hướng dẫn chụp',
                      icon: const Icon(Icons.help_outline, color: Colors.white),
                      onPressed: _showCaptureTips,
                    ),
                  ],
                ),
              ],
            ),
            const Expanded(
              child: Center(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.crop_free_rounded, size: 180, color: AppColors.mintGreen),
                    SizedBox(height: 12),
                    Text(
                      'Đặt toàn bộ đĩa thức ăn vào khung hình.',
                      style: TextStyle(color: Colors.white),
                    ),
                    Text(
                      'Chụp từ trên xuống để nhận diện rõ hơn.',
                      style: TextStyle(color: Colors.white70, fontSize: 12),
                    ),
                  ],
                ),
              ),
            ),
            SizedBox(
              height: 44,
              child: ListView.separated(
                padding: const EdgeInsets.symmetric(horizontal: 16),
                scrollDirection: Axis.horizontal,
                itemCount: _modes.length,
                separatorBuilder: (_, __) => const SizedBox(width: 8),
                itemBuilder: (_, i) => ChoiceChip(
                  label: Text(_modes[i]),
                  selected: _modeIndex == i,
                  onSelected: (_) {
                    setState(() => _modeIndex = i);
                    if (_modes[i] == 'Mã vạch') context.push('/barcode');
                    if (_modes[i] == 'Nhãn OCR') context.push('/ocr');
                    if (_modes[i] == 'Trước/Sau') context.push('/before-after');
                    if (_modes[i] == 'Thủ công') context.push('/search');
                    if (_modes[i] == 'Công thức') context.push('/recipes');
                  },
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 20, horizontal: 32),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  IconButton(
                    tooltip: 'Chọn ảnh từ thư viện',
                    icon: const Icon(Icons.photo_library_outlined, color: Colors.white),
                    onPressed: () => context.push('/gallery'),
                  ),
                  CameraCaptureButton(onPressed: () => context.push('/processing')),
                  IconButton(
                    tooltip: 'Đổi camera trước/sau',
                    icon: const Icon(Icons.flip_camera_ios_outlined, color: Colors.white),
                    onPressed: () => setState(() => _isFrontCamera = !_isFrontCamera),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
