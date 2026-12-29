import 'package:flutter/material.dart';

/// Vietnamese diacritic-friendly food search input bar.
class FoodSearchInput extends StatelessWidget {
  const FoodSearchInput({
    super.key,
    this.controller,
    this.hintText = 'Tìm món ăn (ví dụ: com tam, pho bo)...',
    this.onChanged,
  });

  final TextEditingController? controller;
  final String hintText;
  final ValueChanged<String>? onChanged;

  @override
  Widget build(BuildContext context) {
    return TextField(
      controller: controller,
      onChanged: onChanged,
      decoration: InputDecoration(
        hintText: hintText,
        prefixIcon: const Icon(Icons.search),
      ),
    );
  }
}
