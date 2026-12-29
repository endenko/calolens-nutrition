import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';

/// 5-position main navigation bar with elevated circular Camera button (Section 3.4).
class MainBottomNavBar extends StatelessWidget {
  const MainBottomNavBar({super.key, required this.currentPath});

  final String currentPath;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 76,
      padding: const EdgeInsets.symmetric(horizontal: 8),
      decoration: const BoxDecoration(
        color: AppColors.cardWhite,
        boxShadow: [BoxShadow(color: Color(0x14000000), blurRadius: 12, offset: Offset(0, -2))],
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _NavItem(
            icon: Icons.home_rounded,
            label: 'Trang chủ',
            selected: currentPath == '/home',
            onTap: () => context.go('/home'),
          ),
          _NavItem(
            icon: Icons.menu_book_rounded,
            label: 'Nhật ký',
            selected: currentPath == '/diary',
            onTap: () => context.go('/diary'),
          ),
          Semantics(
            button: true,
            label: 'Chụp ảnh AI',
            child: Transform.translate(
              offset: const Offset(0, -14),
              child: FloatingActionButton(
                heroTag: 'calolens_camera_fab',
                backgroundColor: AppColors.deepForest,
                shape: const CircleBorder(
                  side: BorderSide(color: Color(0xFFC5F267), width: 3),
                ),
                onPressed: () => context.push('/camera'),
                child: const Icon(Icons.qr_code_scanner_rounded, color: Colors.white, size: 28),
              ),
            ),
          ),
          _NavItem(
            icon: Icons.bar_chart_rounded,
            label: 'Thống kê',
            selected: currentPath == '/stats',
            onTap: () => context.go('/stats'),
          ),
          _NavItem(
            icon: Icons.person_rounded,
            label: 'Cá nhân',
            selected: currentPath == '/profile',
            onTap: () => context.go('/profile'),
          ),
        ],
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  const _NavItem({
    required this.icon,
    required this.label,
    required this.selected,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final color = selected ? AppColors.deepForest : AppColors.textSecondary;
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(12),
      child: ConstrainedBox(
        constraints: const BoxConstraints(minWidth: 56, minHeight: 48),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, color: color, size: 24),
            Text(
              label,
              style: TextStyle(
                fontSize: 11,
                fontWeight: selected ? FontWeight.w700 : FontWeight.w500,
                color: color,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
