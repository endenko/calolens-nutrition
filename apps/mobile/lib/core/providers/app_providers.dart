import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../network/api_client.dart';
import '../storage/sync_service.dart';

/// Current authenticated access token (null in offline Guest Mode).
final accessTokenProvider = StateProvider<String?>((ref) => null);

/// Shared Dio API client communicating with CaloLens FastAPI backend.
final apiClientProvider = Provider<CaloLensApiClient>((ref) {
  final token = ref.watch(accessTokenProvider);
  return CaloLensApiClient(accessToken: token);
});

/// Offline sync & idempotent Guest -> Registered migration coordinator.
final syncServiceProvider = Provider<SyncService>((ref) {
  return SyncService(ref.watch(apiClientProvider));
});
