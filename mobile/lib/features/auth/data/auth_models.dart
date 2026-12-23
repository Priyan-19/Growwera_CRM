class UserModel {
  const UserModel({
    required this.id,
    required this.email,
    required this.fullName,
    required this.role,
    required this.isActive,
    required this.totpEnabled,
    required this.totpRequired,
    required this.permissions,
  });

  final String id;
  final String email;
  final String fullName;
  final String role;
  final bool isActive;
  final bool totpEnabled;
  final bool totpRequired;
  final List<String> permissions;

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id']?.toString() ?? '',
      email: json['email']?.toString() ?? '',
      fullName: json['full_name']?.toString() ?? '',
      role: json['role']?.toString() ?? 'EMPLOYEE',
      isActive: json['is_active'] == true,
      totpEnabled: json['totp_enabled'] == true,
      totpRequired: json['totp_required'] == true,
      permissions: (json['permissions'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
    );
  }

  String get initials {
    final parts = fullName.trim().split(RegExp(r'\s+'));
    if (parts.isEmpty || parts.first.isEmpty) return 'U';
    return parts.map((p) => p[0]).take(2).join().toUpperCase();
  }
}

enum LoginStepStatus { authenticated, totpRequired, totpSetupRequired }

class LoginStepResult {
  const LoginStepResult({required this.status, this.challengeToken});

  final LoginStepStatus status;
  final String? challengeToken;
}

class TotpSetupPayload {
  const TotpSetupPayload({
    required this.secret,
    required this.otpauthUri,
    required this.qrSvg,
  });

  final String secret;
  final String otpauthUri;
  final String qrSvg;

  factory TotpSetupPayload.fromJson(Map<String, dynamic> json) {
    return TotpSetupPayload(
      secret: json['secret']?.toString() ?? '',
      otpauthUri: json['otpauth_uri']?.toString() ?? '',
      qrSvg: json['qr_svg']?.toString() ?? '',
    );
  }
}
