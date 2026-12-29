import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

/// Offline-first Vietnamese food catalog bundled right inside the native APK
/// (`assets/data/vietnamese_foods_seed.json`, 170 foods / 16 categories).
///
/// Missing nutrient values stay `null` — never coerced to `0`.
class OfflineFoodCatalog {
  OfflineFoodCatalog._();

  static final OfflineFoodCatalog instance = OfflineFoodCatalog._();

  List<Map<String, dynamic>> _foods = const [];
  List<Map<String, dynamic>> _categories = const [];
  bool _loaded = false;

  bool get isLoaded => _loaded;
  List<Map<String, dynamic>> get foods => _foods;
  List<Map<String, dynamic>> get categories => _categories;

  Future<void> ensureLoaded() async {
    if (_loaded) return;
    final raw = await rootBundle.loadString('assets/data/vietnamese_foods_seed.json');
    final decoded = Map<String, dynamic>.from(jsonDecode(raw) as Map);
    _categories = (decoded['categories'] as List<dynamic>? ?? const [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList(growable: false);
    _foods = (decoded['foods'] as List<dynamic>? ?? const [])
        .map((e) => _normalizeRecord(Map<String, dynamic>.from(e as Map)))
        .toList(growable: false);
    _loaded = true;
  }

  static Map<String, dynamic> _normalizeRecord(Map<String, dynamic> f) {
    return {
      'food_id': f['food_id'],
      'name_vi': f['name_vi'],
      'name_en': f['name_en'],
      'aliases': List<String>.from(f['aliases'] as List? ?? const []),
      'category': f['category'],
      'edible_portion_ratio': (f['edible_portion_ratio'] as num?)?.toDouble() ?? 1.0,
      'density_g_per_ml': (f['density_g_per_ml'] as num?)?.toDouble(),
      'data_source': 'calolens_vn_seed',
      'source_version': f['source_version'] ?? '0.7.0',
      'verification_status': 'pending_review',
      'serving_units': f['serving_units'] ?? const [],
      'nutrients_per_100g': {
        'calories_kcal': f['calories_kcal'],
        'protein_g': f['protein_g'],
        'carbs_g': f['carbs_g'],
        'fat_g': f['fat_g'],
        'fiber_g': f['fiber_g'],
        'sugar_g': f['sugar_g'],
        'sodium_mg': f['sodium_mg'],
      },
    };
  }

  /// Diacritic-insensitive Vietnamese normalization preserving `đ -> d`.
  static String normalizeVi(String input) {
    var s = input.replaceAll('đ', 'd').replaceAll('Đ', 'D').toLowerCase().trim();
    const groups = {
      'a': 'àáạảãâầấậẩẫăằắặẳẵ',
      'e': 'èéẹẻẽêềếệểễ',
      'i': 'ìíịỉĩ',
      'o': 'òóọỏõôồốộổỗơờớợởỡ',
      'u': 'ùúụủũưừứựửữ',
      'y': 'ỳýỵỷỹ',
    };
    groups.forEach((ascii, chars) {
      for (final ch in chars.split('')) {
        s = s.replaceAll(ch, ascii);
      }
    });
    return s.replaceAll(RegExp(r'\s+'), ' ');
  }

  /// Exact diacritic match ranks above unaccented match (`bò` != `bơ`).
  List<Map<String, dynamic>> search(String query, {String? category, int limit = 40}) {
    final rawQ = query.toLowerCase().trim().replaceAll(RegExp(r'\s+'), ' ');
    final normQ = normalizeVi(query);
    final pool = (category == null || category.isEmpty)
        ? _foods
        : _foods.where((f) => f['category'] == category).toList(growable: false);
    if (normQ.isEmpty) return pool.take(limit).toList(growable: false);

    final scored = <(int, Map<String, dynamic>)>[];
    for (final f in pool) {
      final rawName = (f['name_vi']?.toString() ?? '').toLowerCase();
      final normName = normalizeVi(rawName);
      final nameEn = normalizeVi(f['name_en']?.toString() ?? '');
      final aliases = (f['aliases'] as List<dynamic>? ?? const [])
          .map((a) => a.toString().toLowerCase())
          .toList(growable: false);
      final normAliases = aliases.map(normalizeVi).toList(growable: false);

      int score = 0;
      if (rawName == rawQ) {
        score = 120;
      } else if (aliases.contains(rawQ)) {
        score = 112;
      } else if (normName == normQ) {
        score = 100;
      } else if (normAliases.contains(normQ)) {
        score = 90;
      } else if (normName.startsWith(normQ)) {
        score = 85;
      } else if (normName.contains(normQ)) {
        score = 70;
      } else if (normAliases.any((a) => a.contains(normQ))) {
        score = 60;
      } else if (nameEn.contains(normQ)) {
        score = 50;
      }
      if (score > 0) scored.add((score, f));
    }
    scored.sort((a, b) => b.$1.compareTo(a.$1));
    return scored.take(limit).map((e) => e.$2).toList(growable: false);
  }

  /// Scale nutrient profile deterministically for [grams]. Keeps `null` as `null`.
  static Map<String, double?> scaleNutrients(Map<String, dynamic> food, double grams) {
    final p = Map<String, dynamic>.from(food['nutrients_per_100g'] as Map? ?? const {});
    double? sc(Object? raw) {
      if (raw == null) return null;
      final n = double.tryParse(raw.toString());
      if (n == null) return null;
      return ((n * grams / 100.0) * 10).round() / 10.0;
    }

    return {
      'calories_kcal': sc(p['calories_kcal']),
      'protein_g': sc(p['protein_g']),
      'carbs_g': sc(p['carbs_g']),
      'fat_g': sc(p['fat_g']),
      'fiber_g': sc(p['fiber_g']),
      'sugar_g': sc(p['sugar_g']),
      'sodium_mg': sc(p['sodium_mg']),
    };
  }
}
