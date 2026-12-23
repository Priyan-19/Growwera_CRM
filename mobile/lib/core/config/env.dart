enum AppEnvironment { dev, staging, prod }

class AppConfig {
  static const String appVersion = String.fromEnvironment('APP_VERSION', defaultValue: '1.0.0');
  static const int appBuildNumber = int.fromEnvironment('APP_BUILD', defaultValue: 1);
  static const String _envName = String.fromEnvironment('ENV', defaultValue: 'dev');
  static const String _apiBaseOverride = String.fromEnvironment('API_BASE_URL');
  static const String _graphqlOverride = String.fromEnvironment('GRAPHQL_URL');

  static AppEnvironment get environment {
    switch (_envName.toLowerCase()) {
      case 'prod':
      case 'production':
        return AppEnvironment.prod;
      case 'staging':
        return AppEnvironment.staging;
      default:
        return AppEnvironment.dev;
    }
  }

  static String? _runtimeBaseHost;

  static void setDevBaseHost(String hostUrl) {
    _runtimeBaseHost = hostUrl.replaceAll(RegExp(r'/+$'), '');
  }

  static String get apiBaseUrl {
    if (_apiBaseOverride.isNotEmpty) return _apiBaseOverride;
    if (environment == AppEnvironment.dev && _runtimeBaseHost != null) {
      return '$_runtimeBaseHost/api/v1';
    }
    switch (environment) {
      case AppEnvironment.prod:
        return 'https://api.growwera.in/api/v1';
      case AppEnvironment.staging:
        return 'https://staging-api.growwera.in/api/v1';
      case AppEnvironment.dev:
        return 'http://127.0.0.1:8000/api/v1';
    }
  }

  static String get graphqlUrl {
    if (_graphqlOverride.isNotEmpty) return _graphqlOverride;
    if (environment == AppEnvironment.dev && _runtimeBaseHost != null) {
      return '$_runtimeBaseHost/graphql/';
    }
    switch (environment) {
      case AppEnvironment.prod:
        return 'https://api.growwera.in/graphql/';
      case AppEnvironment.staging:
        return 'https://staging-api.growwera.in/graphql/';
      case AppEnvironment.dev:
        return 'http://127.0.0.1:8000/graphql/';
    }
  }
}
