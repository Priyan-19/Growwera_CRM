# Growwera Mobile — Testing & Build Report

## 1. Static Analysis
- Command: `flutter analyze`
- Result: **Passed — No issues found** (`8.0s`)

## 2. Automated Unit & Widget Tests
- Command: `flutter test`
- Result: **4/4 tests passed**:
  - `test/formatters_test.dart`: `formatLabel`, `formatCurrencyInr`, `formatDateShort` (3/3 passed)
  - `test/widget_test.dart`: `LoginScreen` renders credentials form and transitions to TOTP 2FA verification step (1/1 passed)

## 3. Android Build Validation
- Command: `flutter build apk --release`
- Result: **Blocked by local environment**
  - `C:\Users\Priyan\AppData\Local\Android\Sdk` does not have NDK `28.2.13676358` installed (`sdkmanager` returned `Package 28.2.13676358 not found`).
  - Resolution: Install Android NDK `28.2.13676358` via Android Studio → SDK Manager → SDK Tools → NDK (Side by side).

## 4. iOS Build Validation
- Status: **Not built on Windows** (requires macOS + Xcode). All iOS project files, `Info.plist`, `AppIcon.appiconset`, and `LaunchScreen` assets are configured under `mobile/ios/`.
