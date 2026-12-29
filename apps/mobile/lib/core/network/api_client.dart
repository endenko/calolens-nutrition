import 'package:dio/dio.dart';

import '../config/app_config.dart';

/// Shared Dio API client communicating with the CaloLens FastAPI backend.
class CaloLensApiClient {
  CaloLensApiClient({String? baseUrl, String? accessToken})
      : _dio = Dio(
          BaseOptions(
            baseUrl: baseUrl ?? AppConfig.apiBaseUrl,
            connectTimeout: const Duration(seconds: 15),
            receiveTimeout: const Duration(seconds: 30),
            headers: {
              'Accept': 'application/json',
              if (accessToken != null && accessToken.isNotEmpty)
                'Authorization': 'Bearer $accessToken',
            },
          ),
        );

  final Dio _dio;

  Future<Response<dynamic>> get(
    String path, {
    Map<String, dynamic>? queryParameters,
  }) =>
      _dio.get(path, queryParameters: queryParameters);

  Future<Response<dynamic>> post(
    String path, {
    Object? data,
  }) =>
      _dio.post(path, data: data);

  Future<Response<dynamic>> patch(
    String path, {
    Object? data,
  }) =>
      _dio.patch(path, data: data);

  Future<Response<dynamic>> delete(String path) => _dio.delete(path);
}
