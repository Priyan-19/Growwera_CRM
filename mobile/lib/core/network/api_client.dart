import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../config/env.dart';
import '../storage/token_storage.dart';

class ApiException implements Exception {
  ApiException(this.statusCode, this.message, [this.details]);

  final int statusCode;
  final String message;
  final dynamic details;

  @override
  String toString() => message;
}

final tokenStorageProvider = Provider<TokenStorage>((ref) => TokenStorage());

final apiClientProvider = Provider<ApiClient>((ref) {
  return ApiClient(ref.watch(tokenStorageProvider));
});

class ApiClient {
  ApiClient(this._storage, {Dio? dio})
      : _dio = dio ??
            Dio(
              BaseOptions(
                baseUrl: AppConfig.apiBaseUrl,
                connectTimeout: const Duration(seconds: 15),
                receiveTimeout: const Duration(seconds: 25),
                headers: {'Content-Type': 'application/json'},
                validateStatus: (status) => status != null && status < 600,
              ),
            ) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final access = await _storage.getAccessToken();
          if (access != null && access.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $access';
          }
          final csrf = await _storage.getCsrfToken();
          final refresh = await _storage.getRefreshToken();
          final cookies = <String>[
            if (csrf != null && csrf.isNotEmpty) 'csrftoken=$csrf',
            if (refresh != null && refresh.isNotEmpty) 'refresh_token=$refresh',
          ];
          if (cookies.isNotEmpty) {
            options.headers['Cookie'] = cookies.join('; ');
          }
          final method = options.method.toUpperCase();
          if (csrf != null &&
              csrf.isNotEmpty &&
              ['POST', 'PUT', 'PATCH', 'DELETE'].contains(method)) {
            options.headers['X-CSRFToken'] = csrf;
          }
          handler.next(options);
        },
        onResponse: (response, handler) async {
          await _captureCookies(response.headers.map['set-cookie']);
          handler.next(response);
        },
      ),
    );
  }

  final TokenStorage _storage;
  final Dio _dio;
  Future<String?>? _refreshFuture;
  VoidCallback? onUnauthorized;

  Future<void> _captureCookies(List<String>? setCookies) async {
    if (setCookies == null) return;
    for (final raw in setCookies) {
      final firstPart = raw.split(';').first.trim();
      final eqIdx = firstPart.indexOf('=');
      if (eqIdx <= 0) continue;
      final name = firstPart.substring(0, eqIdx).trim();
      final value = firstPart.substring(eqIdx + 1).trim();
      if (name == 'csrftoken' && value.isNotEmpty) {
        await _storage.setCsrfToken(value);
      } else if (name == 'refresh_token') {
        if (value.isEmpty || raw.toLowerCase().contains('max-age=0')) {
          await _storage.setRefreshToken(null);
        } else {
          await _storage.setRefreshToken(value);
        }
      }
    }
  }

  Future<void> ensureCsrfCookie() async {
    final existing = await _storage.getCsrfToken();
    if (existing != null && existing.isNotEmpty) return;
    try {
      await _dio.get<dynamic>('/auth/csrf/');
    } catch (_) {
      // Ignore network errors during preflight
    }
  }

  bool _shouldAttemptRefresh(String path) {
    return !(path.startsWith('/auth/login') ||
        path.startsWith('/auth/refresh') ||
        path.startsWith('/auth/logout') ||
        path.startsWith('/auth/totp/'));
  }

  Future<String?> refreshAccessToken() {
    if (_refreshFuture != null) return _refreshFuture!;
    _refreshFuture = () async {
      try {
        await ensureCsrfCookie();
        final refresh = await _storage.getRefreshToken();
        if (refresh == null || refresh.isEmpty) {
          await _storage.clearAll();
          onUnauthorized?.call();
          return null;
        }
        final res = await _dio.post<dynamic>(
          '/auth/refresh/',
          data: {'refresh': refresh},
        );
        if (res.statusCode == 200 && res.data is Map) {
          final access = (res.data as Map)['access']?.toString();
          if (access != null && access.isNotEmpty) {
            await _storage.setAccessToken(access);
            return access;
          }
        }
        await _storage.clearAll();
        onUnauthorized?.call();
        return null;
      } catch (_) {
        return null;
      } finally {
        _refreshFuture = null;
      }
    }();
    return _refreshFuture!;
  }

  Future<dynamic> request(
    String path, {
    String method = 'GET',
    dynamic data,
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) async {
    try {
      var response = await _dio.request<dynamic>(
        path,
        data: data,
        queryParameters: queryParameters,
        options: (options ?? Options()).copyWith(method: method),
      );

      final hasAccess = (await _storage.getAccessToken())?.isNotEmpty ?? false;
      if (response.statusCode == 401 && hasAccess && _shouldAttemptRefresh(path)) {
        final next = await refreshAccessToken();
        if (next != null) {
          response = await _dio.request<dynamic>(
            path,
            data: data,
            queryParameters: queryParameters,
            options: (options ?? Options()).copyWith(method: method),
          );
        }
      }

      final status = response.statusCode ?? 500;
      if (status == 204) return null;
      if (status >= 200 && status < 300) {
        return response.data;
      }
      throw _buildException(status, response.data);
    } on DioException catch (e) {
      if (e.response != null) {
        throw _buildException(e.response!.statusCode ?? 500, e.response!.data);
      }
      throw ApiException(0, e.message ?? 'Network error. Please check your connection.');
    }
  }

  Future<Map<String, dynamic>> graphql(
    String query, {
    Map<String, dynamic>? variables,
  }) async {
    try {
      var response = await _dio.post<dynamic>(
        AppConfig.graphqlUrl,
        data: {'query': query, if (variables != null) 'variables': variables},
      );
      final hasAccess = (await _storage.getAccessToken())?.isNotEmpty ?? false;
      if (response.statusCode == 401 && hasAccess) {
        final next = await refreshAccessToken();
        if (next != null) {
          response = await _dio.post<dynamic>(
            AppConfig.graphqlUrl,
            data: {'query': query, if (variables != null) 'variables': variables},
          );
        }
      }
      final status = response.statusCode ?? 500;
      final payload = response.data is Map ? Map<String, dynamic>.from(response.data as Map) : <String, dynamic>{};
      final errors = payload['errors'];
      if (status < 200 || status >= 300 || (errors is List && errors.isNotEmpty)) {
        final msg = (errors is List && errors.isNotEmpty && errors.first is Map)
            ? (errors.first as Map)['message']?.toString() ?? 'GraphQL request failed'
            : 'GraphQL request failed';
        throw ApiException(status, msg, errors);
      }
      return Map<String, dynamic>.from((payload['data'] as Map?) ?? {});
    } on DioException catch (e) {
      throw ApiException(0, e.message ?? 'GraphQL network error.');
    }
  }

  Future<Uint8List> downloadBytes(String path) async {
    var response = await _dio.get<List<int>>(
      path,
      options: Options(responseType: ResponseType.bytes),
    );
    final hasAccess = (await _storage.getAccessToken())?.isNotEmpty ?? false;
    if (response.statusCode == 401 && hasAccess) {
      final next = await refreshAccessToken();
      if (next != null) {
        response = await _dio.get<List<int>>(
          path,
          options: Options(responseType: ResponseType.bytes),
        );
      }
    }
    final status = response.statusCode ?? 500;
    if (status < 200 || status >= 300 || response.data == null) {
      throw ApiException(status, 'Download failed');
    }
    return Uint8List.fromList(response.data!);
  }

  Future<dynamic> uploadMultipart(String path, String filePath, String fileName) async {
    final formData = FormData.fromMap({
      'file': await MultipartFile.fromFile(filePath, filename: fileName),
    });
    return request(
      path,
      method: 'POST',
      data: formData,
      options: Options(contentType: 'multipart/form-data'),
    );
  }

  ApiException _buildException(int status, dynamic data) {
    if (data is Map) {
      final err = data['error'];
      if (err is Map) {
        final details = err['details'];
        if (details is Map && details['detail'] != null) {
          return ApiException(status, details['detail'].toString(), data);
        }
        if (details is List && details.isNotEmpty) {
          return ApiException(status, details.first.toString(), data);
        }
        if (details != null) {
          return ApiException(status, details.toString(), data);
        }
      }
      if (data['detail'] != null) {
        return ApiException(status, data['detail'].toString(), data);
      }
    }
    return ApiException(status, 'Request failed ($status)', data);
  }
}
