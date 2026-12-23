import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:growwera_crm/core/network/api_client.dart';
import 'package:growwera_crm/core/storage/token_storage.dart';
import 'package:growwera_crm/core/theme/app_theme.dart';
import 'package:growwera_crm/features/auth/presentation/auth_controller.dart';
import 'package:growwera_crm/features/auth/presentation/login_screen.dart';

class _FakeStorage extends TokenStorage {
  String? _access;
  String? _refresh;
  String? _csrf;

  @override
  Future<String?> getAccessToken() async => _access;
  @override
  Future<void> setAccessToken(String? token) async => _access = token;
  @override
  Future<String?> getRefreshToken() async => _refresh;
  @override
  Future<void> setRefreshToken(String? token) async => _refresh = token;
  @override
  Future<String?> getCsrfToken() async => _csrf;
  @override
  Future<void> setCsrfToken(String? token) async => _csrf = token;
  @override
  Future<void> clearAll() async {
    _access = null;
    _refresh = null;
    _csrf = null;
  }
}

class _FakeApiClient extends ApiClient {
  _FakeApiClient(super.storage);

  @override
  Future<void> ensureCsrfCookie() async {}

  @override
  Future<dynamic> request(
    String path, {
    String method = 'GET',
    dynamic data,
    Map<String, dynamic>? queryParameters,
    dynamic options,
  }) async {
    if (path == '/auth/login/') {
      return {
        'totp_required': true,
        'challenge_token': 'signed-challenge',
      };
    }
    return {};
  }
}

void main() {
  testWidgets('LoginScreen renders credentials form and transitions to TOTP step',
      (tester) async {
    final storage = _FakeStorage();
    final client = _FakeApiClient(storage);

    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          tokenStorageProvider.overrideWithValue(storage),
          apiClientProvider.overrideWithValue(client),
          authProvider.overrideWith((ref) => AuthController(client, storage)),
        ],
        child: MaterialApp(
          theme: AppTheme.light(),
          home: const LoginScreen(),
        ),
      ),
    );

    expect(find.text('Agency CRM'), findsOneWidget);
    expect(find.text('Sign in to your account'), findsOneWidget);
    expect(find.text('Sign in'), findsOneWidget);

    await tester.enterText(find.byType(TextFormField).at(0), 'owner@growwera.in');
    await tester.enterText(find.byType(TextFormField).at(1), 'Growwera@2026!');
    await tester.tap(find.text('Sign in'));
    await tester.pumpAndSettle();

    expect(find.text('Two-factor authentication'), findsOneWidget);
    expect(find.text('Verify & Sign in'), findsOneWidget);
  });
}
