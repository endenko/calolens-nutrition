import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';
import '../../core/theme/app_spacing.dart';

/// SCREEN 02 & 03 — Two-step Onboarding (Introduction + Feature Introduction).
class OnboardingScreen extends StatefulWidget {
  const OnboardingScreen({super.key});

  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen> {
  final PageController _controller = PageController();
  int _page = 0;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.xxl),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Align(
                alignment: Alignment.centerRight,
                child: TextButton(
                  onPressed: () => context.go('/home'),
                  child: const Text('Bỏ qua'),
                ),
              ),
              Expanded(
                child: PageView(
                  controller: _controller,
                  onPageChanged: (i) => setState(() => _page = i),
                  children: [
                    _OnboardingSlide(
                      icon: Icons.camera_enhance_rounded,
                      title: 'Hiểu bữa ăn chỉ qua một bức ảnh',
                      description:
                          'Chụp ảnh món ăn để nhận diện thành phần và ước tính dinh dưỡng '
                          'trong vài bước.',
                      chips: const ['Nhận diện món Việt', 'Ước lượng minh bạch'],
                    ),
                    _OnboardingSlide(
                      icon: Icons.auto_awesome_outlined,
                      title: 'Công cụ theo dõi toàn diện',
                      description:
                          'Kết hợp AI nhận diện nhiều món, ước lượng khẩu phần có khoảng sai số, '
                          'lịch sử dinh dưỡng và quét nhãn OCR ngoại tuyến.',
                      chips: const [
                        'Nhận diện AI',
                        'Ước lượng khẩu phần',
                        'Theo dõi calo',
                        'Lịch sử dinh dưỡng',
                        'Ẩm thực Việt Nam',
                      ],
                    ),
                  ],
                ),
              ),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  for (var i = 0; i < 2; i++)
                    Container(
                      margin: const EdgeInsets.symmetric(horizontal: 4, vertical: 12),
                      width: _page == i ? 24 : 8,
                      height: 8,
                      decoration: BoxDecoration(
                        color: _page == i ? AppColors.primaryGreen : AppColors.mintGreen,
                        borderRadius: BorderRadius.circular(4),
                      ),
                    ),
                ],
              ),
              ElevatedButton(
                onPressed: () {
                  if (_page == 0) {
                    _controller.nextPage(
                      duration: const Duration(milliseconds: 250),
                      curve: Curves.easeOut,
                    );
                  } else {
                    context.go('/personal-info');
                  }
                },
                child: Text(_page == 0 ? 'Tiếp tục' : 'Thiết lập tùy chọn cá nhân'),
              ),
              const SizedBox(height: AppSpacing.sm),
              OutlinedButton(
                onPressed: () => context.push('/login'),
                child: const Text('Đăng nhập / Đồng bộ đám mây'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _OnboardingSlide extends StatelessWidget {
  const _OnboardingSlide({
    required this.icon,
    required this.title,
    required this.description,
    required this.chips,
  });

  final IconData icon;
  final String title;
  final String description;
  final List<String> chips;

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(icon, size: 84, color: AppColors.primaryGreen),
        const SizedBox(height: AppSpacing.xl),
        Text(title, style: Theme.of(context).textTheme.headlineLarge, textAlign: TextAlign.center),
        const SizedBox(height: AppSpacing.md),
        Text(description, textAlign: TextAlign.center),
        const SizedBox(height: AppSpacing.xl),
        Wrap(
          alignment: WrapAlignment.center,
          spacing: 8,
          runSpacing: 8,
          children: [for (final c in chips) Chip(label: Text(c))],
        ),
      ],
    );
  }
}
