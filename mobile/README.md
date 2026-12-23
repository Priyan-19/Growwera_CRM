# Growwera Agency CRM — Mobile (Flutter)

Production Flutter application for Android and iOS, integrated with the existing Growwera Django REST & GraphQL backend.

## Run Locally
```powershell
cd d:\Growwera-\mobile
flutter pub get

# Android Emulator (defaults to http://10.0.2.2:8000/api/v1)
flutter run

# Custom Backend URL (e.g. physical device on local Wi-Fi)
flutter run --dart-define=API_BASE_URL=http://192.168.1.100:8000/api/v1 --dart-define=GRAPHQL_URL=http://192.168.1.100:8000/graphql/
```

## Test & Analyze
```powershell
flutter analyze
flutter test
```

## Release Builds
```powershell
# Android APK / App Bundle
flutter build apk --release
flutter build appbundle --release

# iOS (requires macOS + Xcode)
flutter build ios --release
```
