import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

/// Persistent offline-first meal & water log stored directly on the phone.
/// Works instantly with zero internet connection or login required.
class LocalMealStore {
  LocalMealStore._();

  static final LocalMealStore instance = LocalMealStore._();
  static const _mealsKey = 'calolens_local_meals_v1';
  static const _waterKey = 'calolens_local_water_v1';

  Future<String> _todayKey() async {
    final now = DateTime.now();
    return '${now.year}-${now.month.toString().padLeft(2, '0')}-${now.day.toString().padLeft(2, '0')}';
  }

  Future<List<Map<String, dynamic>>> loadMeals({String? dateKey}) async {
    final prefs = await SharedPreferences.getInstance();
    final key = dateKey ?? await _todayKey();
    final raw = prefs.getString(_mealsKey);
    if (raw == null || raw.isEmpty) return const [];
    final map = Map<String, dynamic>.from(jsonDecode(raw) as Map);
    final list = map[key] as List<dynamic>? ?? const [];
    return list.map((e) => Map<String, dynamic>.from(e as Map)).toList();
  }

  Future<void> addMeal(Map<String, dynamic> meal, {String? dateKey}) async {
    final prefs = await SharedPreferences.getInstance();
    final key = dateKey ?? await _todayKey();
    final raw = prefs.getString(_mealsKey);
    final map = raw == null || raw.isEmpty
        ? <String, dynamic>{}
        : Map<String, dynamic>.from(jsonDecode(raw) as Map);
    final list = List<dynamic>.from(map[key] as List? ?? const []);
    list.add(meal);
    map[key] = list;
    await prefs.setString(_mealsKey, jsonEncode(map));
  }

  Future<void> deleteMeal(int index, {String? dateKey}) async {
    final prefs = await SharedPreferences.getInstance();
    final key = dateKey ?? await _todayKey();
    final raw = prefs.getString(_mealsKey);
    if (raw == null || raw.isEmpty) return;
    final map = Map<String, dynamic>.from(jsonDecode(raw) as Map);
    final list = List<dynamic>.from(map[key] as List? ?? const []);
    if (index >= 0 && index < list.length) {
      list.removeAt(index);
      map[key] = list;
      await prefs.setString(_mealsKey, jsonEncode(map));
    }
  }

  Future<int> loadWaterMl({String? dateKey}) async {
    final prefs = await SharedPreferences.getInstance();
    final key = dateKey ?? await _todayKey();
    final raw = prefs.getString(_waterKey);
    if (raw == null || raw.isEmpty) return 0;
    final map = Map<String, dynamic>.from(jsonDecode(raw) as Map);
    return (map[key] as num?)?.toInt() ?? 0;
  }

  Future<int> addWaterMl(int delta, {String? dateKey}) async {
    final prefs = await SharedPreferences.getInstance();
    final key = dateKey ?? await _todayKey();
    final raw = prefs.getString(_waterKey);
    final map = raw == null || raw.isEmpty
        ? <String, dynamic>{}
        : Map<String, dynamic>.from(jsonDecode(raw) as Map);
    final next = (((map[key] as num?)?.toInt() ?? 0) + delta).clamp(0, 10000);
    map[key] = next;
    await prefs.setString(_waterKey, jsonEncode(map));
    return next;
  }

  Future<Map<String, dynamic>> exportAll() async {
    final prefs = await SharedPreferences.getInstance();
    final mealsRaw = prefs.getString(_mealsKey);
    final waterRaw = prefs.getString(_waterKey);
    return {
      'exported_at': DateTime.now().toIso8601String(),
      'storage': 'local_device_shared_preferences',
      'meals': mealsRaw == null || mealsRaw.isEmpty ? {} : jsonDecode(mealsRaw),
      'water': waterRaw == null || waterRaw.isEmpty ? {} : jsonDecode(waterRaw),
    };
  }

  Future<void> clearAll() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_mealsKey);
    await prefs.remove(_waterKey);
  }
}
