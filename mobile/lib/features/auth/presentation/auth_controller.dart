import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/storage/token_storage.dart';
import '../data/auth_models.dart';

class AuthState {
  const AuthState({
    this.user,
    this.initializing = true,
  });

  final UserModel? user;
  final bool initializing;

  bool get isAuthenticated => user != null;

  bool hasPermission(String perm) {
    final u = user;
    if (u == null) return false;
    if (u.role == 'OWNER') return true;
    return u.permissions.contains('*') || u.permissions.contains(perm);
  }

  AuthState copyWith({
    UserModel? user,
    bool clearUser = false,
    bool? initializing,
  }) {
    return AuthState(
      user: clearUser ? null : (user ?? this.user),
      initializing: initializing ?? this.initializing,
    );
  }
}

final authProvider = StateNotifierProvider<AuthController, AuthState>((ref) {
  final client = ref.watch(apiClientProvider);
  final storage = ref.watch(tokenStorageProvider);
  final ctrl = AuthController(client, storage);
  client.onUnauthorized = ctrl.handleUnauthorized;
  return ctrl;
});

class AuthController extends StateNotifier<AuthState> {
  AuthController(this._client, this._storage) : super(const AuthState());

  final ApiClient _client;
  final TokenStorage _storage;

  Future<void> initialize() async {
    try {
      await _client.ensureCsrfCookie();
      final access = await _client.refreshAccessToken();
      if (access != null && access.isNotEmpty) {
        final me = await _client.request('/auth/me/');
        if (me is Map<String, dynamic>) {
          state = state.copyWith(user: UserModel.fromJson(me), initializing: false);
          return;
        }
      }
    } catch (_) {
      await _storage.clearAll();
    }
    state = state.copyWith(clearUser: true, initializing: false);
  }

  void handleUnauthorized() {
    state = state.copyWith(clearUser: true, initializing: false);
  }

  Future<LoginStepResult> login(String email, String password) async {
    await _client.ensureCsrfCookie();
    final res = await _client.request(
      '/auth/login/',
      method: 'POST',
      data: {'email': email.trim(), 'password': password},
    );
    if (res is Map<String, dynamic>) {
      if (res['totp_required'] == true && res['challenge_token'] != null) {
        return LoginStepResult(
          status: LoginStepStatus.totpRequired,
          challengeToken: res['challenge_token'].toString(),
        );
      }
      if (res['totp_setup_required'] == true && res['challenge_token'] != null) {
        return LoginStepResult(
          status: LoginStepStatus.totpSetupRequired,
          challengeToken: res['challenge_token'].toString(),
        );
      }
      if (res['access'] != null && res['user'] is Map) {
        await _storage.setAccessToken(res['access'].toString());
        state = state.copyWith(
          user: UserModel.fromJson(Map<String, dynamic>.from(res['user'] as Map)),
          initializing: false,
        );
        return const LoginStepResult(status: LoginStepStatus.authenticated);
      }
    }
    throw ApiException(500, 'Unexpected login response.');
  }

  Future<void> verifyTotpLogin(String challengeToken, String code) async {
    await _client.ensureCsrfCookie();
    final res = await _client.request(
      '/auth/totp/verify-login/',
      method: 'POST',
      data: {'challenge_token': challengeToken, 'code': code},
    );
    if (res is Map && res['access'] != null && res['user'] is Map) {
      await _storage.setAccessToken(res['access'].toString());
      state = state.copyWith(
        user: UserModel.fromJson(Map<String, dynamic>.from(res['user'] as Map)),
        initializing: false,
      );
      return;
    }
    throw ApiException(500, 'Unexpected verification response.');
  }

  Future<TotpSetupPayload> initTotpSetup([String? challengeToken]) async {
    await _client.ensureCsrfCookie();
    final res = await _client.request(
      '/auth/totp/setup/',
      method: 'POST',
      data: challengeToken != null ? {'challenge_token': challengeToken} : <String, dynamic>{},
    );
    return TotpSetupPayload.fromJson(Map<String, dynamic>.from(res as Map));
  }

  Future<void> confirmTotpSetup(String code, [String? challengeToken]) async {
    await _client.ensureCsrfCookie();
    final res = await _client.request(
      '/auth/totp/confirm/',
      method: 'POST',
      data: {
        'code': code,
        if (challengeToken != null) 'challenge_token': challengeToken,
      },
    );
    if (res is Map) {
      if (res['access'] != null) {
        await _storage.setAccessToken(res['access'].toString());
      }
      if (res['user'] is Map) {
        state = state.copyWith(
          user: UserModel.fromJson(Map<String, dynamic>.from(res['user'] as Map)),
          initializing: false,
        );
      }
    }
  }

  Future<void> disableTotp(String password, String code) async {
    await _client.ensureCsrfCookie();
    final res = await _client.request(
      '/auth/totp/disable/',
      method: 'POST',
      data: {'password': password, 'code': code},
    );
    if (res is Map && res['user'] is Map) {
      state = state.copyWith(
        user: UserModel.fromJson(Map<String, dynamic>.from(res['user'] as Map)),
      );
    }
  }

  Future<void> logout() async {
    try {
      await _client.ensureCsrfCookie();
      final refresh = await _storage.getRefreshToken();
      await _client.request(
        '/auth/logout/',
        method: 'POST',
        data: refresh != null ? {'refresh': refresh} : <String, dynamic>{},
      );
    } catch (_) {
      // Clear local session regardless
    } finally {
      await _storage.clearAll();
      state = state.copyWith(clearUser: true, initializing: false);
    }
  }
}
