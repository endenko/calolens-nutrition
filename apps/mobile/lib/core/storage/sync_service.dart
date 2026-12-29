import '../network/api_client.dart';

/// Coordinates idempotent offline sync and Guest -> Registered meal migration.
class SyncService {
  SyncService(this._apiClient);

  final CaloLensApiClient _apiClient;

  /// Migrates locally stored guest meals to the authenticated cloud account
  /// using client-generated UUIDs so duplicates are prevented server-side.
  Future<Map<String, dynamic>> migrateGuestMeals(
    List<Map<String, dynamic>> localMeals,
  ) async {
    final response = await _apiClient.post(
      '/auth/migrate-guest',
      data: {'meals': localMeals},
    );
    return Map<String, dynamic>.from(response.data as Map);
  }
}
