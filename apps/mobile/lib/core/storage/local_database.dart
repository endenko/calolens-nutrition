import 'package:drift/drift.dart';

/// Offline-first SQLite schema definitions using Drift.
/// Run `dart run build_runner build` after installing Flutter SDK to generate `.g.dart`.
class LocalMeals extends Table {
  TextColumn get id => text()();
  TextColumn get mealType => text()();
  TextColumn get title => text().nullable()();
  DateTimeColumn get consumedAt => dateTime()();
  RealColumn get totalCaloriesKcal => real().nullable()();
  RealColumn get totalProteinG => real().nullable()();
  RealColumn get totalCarbsG => real().nullable()();
  RealColumn get totalFatG => real().nullable()();
  RealColumn get totalFiberG => real().nullable()();
  TextColumn get syncStatus => text().withDefault(const Constant('local_only'))();

  @override
  Set<Column> get primaryKey => {id};
}

class LocalMealItems extends Table {
  TextColumn get id => text()();
  TextColumn get mealId => text().references(LocalMeals, #id)();
  TextColumn get foodId => text().nullable()();
  TextColumn get itemName => text()();
  RealColumn get edibleWeightG => real()();
  RealColumn get snapshotCaloriesKcal => real().nullable()();
  TextColumn get snapshotSourceId => text().nullable()();

  @override
  Set<Column> get primaryKey => {id};
}

class LocalWaterLogs extends Table {
  TextColumn get id => text()();
  RealColumn get amountMl => real()();
  DateTimeColumn get loggedAt => dateTime()();
  TextColumn get syncStatus => text().withDefault(const Constant('local_only'))();

  @override
  Set<Column> get primaryKey => {id};
}

class SyncQueue extends Table {
  TextColumn get id => text()();
  TextColumn get entityType => text()();
  TextColumn get entityId => text()();
  TextColumn get operation => text()();
  TextColumn get payloadJson => text()();
  IntColumn get attempts => integer().withDefault(const Constant(0))();
  DateTimeColumn get createdAt => dateTime()();

  @override
  Set<Column> get primaryKey => {id};
}
