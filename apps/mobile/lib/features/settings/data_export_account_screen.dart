import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/app_colors.dart';
import '../../core/providers/app_providers.dart';
import '../../core/storage/local_meal_store.dart';
import '../../core/theme/app_spacing.dart';
import '../../shared/widgets/confirmation_bottom_sheet.dart';
import '../../shared/widgets/error_message.dart';

/// SCREEN 32 — Offline-first Data Export & Local Account Reset (works without server).
class DataExportAccountScreen extends ConsumerStatefulWidget {
  const DataExportAccountScreen({super.key});

  @override
  ConsumerState<DataExportAccountScreen> createState() => _DataExportAccountScreenState();
}

class _DataExportAccountScreenState extends ConsumerState<DataExportAccountScreen> {
  bool _loading = false;
  String? _error;
  String? _exportPreview;

  Future<void> _exportData() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final payload = await LocalMealStore.instance.exportAll();
      final formatted = const JsonEncoder.withIndent('  ').convert(payload);
      if (!mounted) return;
      setState(() => _exportPreview = formatted);
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = 'Không thể xuất dữ liệu lúc này: $e');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _deleteAccount() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      await LocalMealStore.instance.clearAll();
      ref.read(accessTokenProvider.notifier).state = null;
      if (mounted) context.go('/login');
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = 'Không thể xóa dữ liệu lúc này: $e');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Xuất dữ liệu & Tài khoản')),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.xxl),
        children: [
          if (_error != null) ...[
            ErrorMessage(message: _error!, onRetry: _exportData),
            const SizedBox(height: AppSpacing.md),
          ],
          ElevatedButton.icon(
            onPressed: _loading ? null : _exportData,
            icon: const Icon(Icons.download),
            label: Text(_loading ? 'Đang xử lý...' : 'Xuất toàn bộ dữ liệu (JSON)'),
          ),
          if (_exportPreview != null) ...[
            const SizedBox(height: AppSpacing.md),
            Container(
              padding: const EdgeInsets.all(AppSpacing.md),
              decoration: BoxDecoration(
                color: AppColors.lightMint,
                borderRadius: BorderRadius.circular(AppSpacing.inputRadius),
              ),
              child: SelectableText(
                _exportPreview!,
                style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
              ),
            ),
          ],
          const SizedBox(height: AppSpacing.lg),
          OutlinedButton.icon(
            style: OutlinedButton.styleFrom(foregroundColor: AppColors.error),
            onPressed: _loading
                ? null
                : () => ConfirmationBottomSheet.show(
                      context,
                      title: 'Xóa tài khoản?',
                      message:
                          'Hành động này sẽ xóa toàn bộ hồ sơ, bữa ăn, ảnh và lịch sử hiệu chỉnh.',
                      confirmLabel: 'Xác nhận xóa',
                      onConfirm: _deleteAccount,
                    ),
            icon: const Icon(Icons.delete_forever),
            label: const Text('Xóa tài khoản'),
          ),
        ],
      ),
    );
  }
}
