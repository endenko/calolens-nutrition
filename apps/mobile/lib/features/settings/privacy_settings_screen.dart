import 'package:flutter/material.dart';

/// SCREEN 31 — Privacy & Settings (explicit consent controls for personal memory & training).
class PrivacySettingsScreen extends StatefulWidget {
  const PrivacySettingsScreen({super.key});

  @override
  State<PrivacySettingsScreen> createState() => _PrivacySettingsScreenState();
}

class _PrivacySettingsScreenState extends State<PrivacySettingsScreen> {
  bool _personalMemory = false;
  bool _modelTrainingConsent = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Quyền riêng tư & Cài đặt')),
      body: ListView(
        children: [
          SwitchListTile(
            title: const Text('Bộ nhớ món ăn cá nhân'),
            subtitle: const Text('Gợi ý khẩu phần quen thuộc từ hiệu chỉnh đã xác nhận'),
            value: _personalMemory,
            onChanged: (v) => setState(() => _personalMemory = v),
          ),
          SwitchListTile(
            title: const Text('Đồng ý cải thiện mô hình chung'),
            subtitle: const Text('Mặc định TẮT. Không bao giờ dùng ảnh cá nhân khi chưa đồng ý.'),
            value: _modelTrainingConsent,
            onChanged: (v) => setState(() => _modelTrainingConsent = v),
          ),
        ],
      ),
    );
  }
}
