import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class TokenStorage {
  TokenStorage([FlutterSecureStorage? storage])
      : _storage = storage ??
            const FlutterSecureStorage(
              aOptions: AndroidOptions(encryptedSharedPreferences: true),
            );

  final FlutterSecureStorage _storage;

  static const _accessKey = 'growwera_access_token';
  static const _refreshKey = 'growwera_refresh_token';
  static const _csrfKey = 'growwera_csrf_token';

  String? _accessCache;
  bool _accessLoaded = false;
  String? _refreshCache;
  bool _refreshLoaded = false;
  String? _csrfCache;
  bool _csrfLoaded = false;

  Future<String?> getAccessToken() async {
    if (_accessLoaded) return _accessCache;
    _accessCache = await _storage.read(key: _accessKey);
    _accessLoaded = true;
    return _accessCache;
  }

  Future<void> setAccessToken(String? token) async {
    _accessCache = token;
    _accessLoaded = true;
    if (token == null) {
      await _storage.delete(key: _accessKey);
    } else {
      await _storage.write(key: _accessKey, value: token);
    }
  }

  Future<String?> getRefreshToken() async {
    if (_refreshLoaded) return _refreshCache;
    _refreshCache = await _storage.read(key: _refreshKey);
    _refreshLoaded = true;
    return _refreshCache;
  }

  Future<void> setRefreshToken(String? token) async {
    _refreshCache = token;
    _refreshLoaded = true;
    if (token == null) {
      await _storage.delete(key: _refreshKey);
    } else {
      await _storage.write(key: _refreshKey, value: token);
    }
  }

  Future<String?> getCsrfToken() async {
    if (_csrfLoaded) return _csrfCache;
    _csrfCache = await _storage.read(key: _csrfKey);
    _csrfLoaded = true;
    return _csrfCache;
  }

  Future<void> setCsrfToken(String? token) async {
    _csrfCache = token;
    _csrfLoaded = true;
    if (token == null) {
      await _storage.delete(key: _csrfKey);
    } else {
      await _storage.write(key: _csrfKey, value: token);
    }
  }

  Future<void> clearAll() async {
    _accessCache = null;
    _refreshCache = null;
    _csrfCache = null;
    _accessLoaded = true;
    _refreshLoaded = true;
    _csrfLoaded = true;
    await Future.wait([
      _storage.delete(key: _accessKey),
      _storage.delete(key: _refreshKey),
      _storage.delete(key: _csrfKey),
    ]);
  }
}
