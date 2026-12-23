import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../shared/widgets/app_widgets.dart';
import '../../auth/data/auth_models.dart';
import '../../auth/presentation/auth_controller.dart';

class SettingsScreen extends ConsumerStatefulWidget {
  const SettingsScreen({super.key});

  @override
  ConsumerState<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends ConsumerState<SettingsScreen> {
  final _companyCtrl = TextEditingController();
  final _currencyCtrl = TextEditingController();
  final _timezoneCtrl = TextEditingController();
  final _countryCtrl = TextEditingController();
  final _gstinCtrl = TextEditingController();
  final _prefixCtrl = TextEditingController();

  final _totpCodeCtrl = TextEditingController();
  final _disablePassCtrl = TextEditingController();
  final _disableCodeCtrl = TextEditingController();

  TotpSetupPayload? _totpSetup;
  bool _loading = true;
  bool _totpBusy = false;
  String? _error;
  String? _savedMsg;
  String? _totpMsg;
  String? _totpErr;

  @override
  void initState() {
    super.initState();
    _loadSettings();
  }

  @override
  void dispose() {
    _companyCtrl.dispose();
    _currencyCtrl.dispose();
    _timezoneCtrl.dispose();
    _countryCtrl.dispose();
    _gstinCtrl.dispose();
    _prefixCtrl.dispose();
    _totpCodeCtrl.dispose();
    _disablePassCtrl.dispose();
    _disableCodeCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadSettings() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final res = await ref.read(apiClientProvider).request('/company/settings/');
      if (!mounted) return;
      final data = Map<String, dynamic>.from(res as Map);
      _companyCtrl.text = data['company_name']?.toString() ?? '';
      _currencyCtrl.text = data['default_currency']?.toString() ?? '';
      _timezoneCtrl.text = data['timezone']?.toString() ?? '';
      _countryCtrl.text = data['country']?.toString() ?? '';
      _gstinCtrl.text = data['gstin']?.toString() ?? '';
      _prefixCtrl.text = data['invoice_prefix']?.toString() ?? '';
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _saveSettings() async {
    setState(() {
      _error = null;
      _savedMsg = null;
    });
    try {
      await ref.read(apiClientProvider).request(
        '/company/settings/',
        method: 'PATCH',
        data: {
          'company_name': _companyCtrl.text.trim(),
          'default_currency': _currencyCtrl.text.trim(),
          'timezone': _timezoneCtrl.text.trim(),
          'country': _countryCtrl.text.trim(),
          'gstin': _gstinCtrl.text.trim(),
          'invoice_prefix': _prefixCtrl.text.trim(),
        },
      );
      if (mounted) setState(() => _savedMsg = 'Company settings saved.');
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  Future<void> _startTotpSetup() async {
    setState(() {
      _totpBusy = true;
      _totpErr = null;
      _totpMsg = null;
    });
    try {
      final data = await ref.read(authProvider.notifier).initTotpSetup();
      if (mounted) {
        setState(() {
          _totpSetup = data;
          _totpCodeCtrl.clear();
        });
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _totpErr = e.message);
    } finally {
      if (mounted) setState(() => _totpBusy = false);
    }
  }

  Future<void> _confirmTotpSetup() async {
    setState(() {
      _totpBusy = true;
      _totpErr = null;
    });
    try {
      await ref.read(authProvider.notifier).confirmTotpSetup(_totpCodeCtrl.text.trim());
      if (mounted) {
        setState(() {
          _totpSetup = null;
          _totpCodeCtrl.clear();
          _totpMsg = 'Two-factor authentication is now enabled.';
        });
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _totpErr = e.message);
    } finally {
      if (mounted) setState(() => _totpBusy = false);
    }
  }

  Future<void> _disableTotp() async {
    setState(() {
      _totpBusy = true;
      _totpErr = null;
    });
    try {
      await ref
          .read(authProvider.notifier)
          .disableTotp(_disablePassCtrl.text, _disableCodeCtrl.text.trim());
      if (mounted) {
        setState(() {
          _disablePassCtrl.clear();
          _disableCodeCtrl.clear();
          _totpMsg = 'Two-factor authentication disabled.';
        });
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _totpErr = e.message);
    } finally {
      if (mounted) setState(() => _totpBusy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(authProvider).user;

    return RefreshIndicator(
      onRefresh: _loadSettings,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('Settings & Administration', style: Theme.of(context).textTheme.headlineMedium),
          const SizedBox(height: 4),
          Text(
            'Company profile, currency, timezone, GSTIN, and security',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 14),
          if (_error != null) ...[
            StatusBanner(message: _error!),
            const SizedBox(height: 10),
          ],
          if (_savedMsg != null) ...[
            StatusBanner(message: _savedMsg!, isError: false),
            const SizedBox(height: 10),
          ],
          if (_loading)
            const LoadingListPlaceholder(count: 2)
          else
            AppCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text('Company Profile & Tax', style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 14),
                  TextField(
                    controller: _companyCtrl,
                    decoration: const InputDecoration(labelText: 'Company Name'),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: _currencyCtrl,
                          decoration: const InputDecoration(labelText: 'Default Currency'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: TextField(
                          controller: _countryCtrl,
                          decoration: const InputDecoration(labelText: 'Country'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  TextField(
                    controller: _timezoneCtrl,
                    decoration: const InputDecoration(labelText: 'Timezone'),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: _gstinCtrl,
                          decoration: const InputDecoration(labelText: 'GSTIN'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: TextField(
                          controller: _prefixCtrl,
                          decoration: const InputDecoration(labelText: 'Invoice Prefix'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    style: ElevatedButton.styleFrom(
                      backgroundColor: AppColors.accent,
                      foregroundColor: AppColors.primary,
                    ),
                    onPressed: _saveSettings,
                    child: const Text('Save Settings'),
                  ),
                ],
              ),
            ),
          const SizedBox(height: 16),
          if (user != null)
            AppCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        'Two-Factor Authentication (TOTP)',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      AppBadge(
                        label: user.totpEnabled ? 'Enabled' : 'Not Enabled',
                        tone: user.totpEnabled ? AppBadgeTone.success : AppBadgeTone.neutral,
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  if (_totpErr != null) ...[
                    StatusBanner(message: _totpErr!),
                    const SizedBox(height: 10),
                  ],
                  if (_totpMsg != null) ...[
                    StatusBanner(message: _totpMsg!, isError: false),
                    const SizedBox(height: 10),
                  ],
                  if (user.totpEnabled)
                    user.totpRequired
                        ? Text(
                            'Two-factor authentication is active and mandatory for ${user.role} accounts.',
                            style: const TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant),
                          )
                        : Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              TextField(
                                controller: _disablePassCtrl,
                                obscureText: true,
                                decoration: const InputDecoration(labelText: 'Current Password'),
                              ),
                              const SizedBox(height: 10),
                              TextField(
                                controller: _disableCodeCtrl,
                                keyboardType: TextInputType.number,
                                maxLength: 6,
                                decoration: const InputDecoration(
                                  counterText: '',
                                  labelText: 'Authenticator Code',
                                ),
                              ),
                              const SizedBox(height: 10),
                              OutlinedButton(
                                onPressed: _totpBusy ? null : _disableTotp,
                                child: Text(_totpBusy ? 'Disabling...' : 'Disable 2FA'),
                              ),
                            ],
                          )
                  else if (_totpSetup != null)
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Center(
                          child: Container(
                            padding: const EdgeInsets.all(8),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(8),
                              border: Border.all(color: AppColors.outlineVariant),
                            ),
                            child: SvgPicture.string(_totpSetup!.qrSvg, width: 130, height: 130),
                          ),
                        ),
                        const SizedBox(height: 10),
                        SelectableText(
                          _totpSetup!.secret,
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
                        ),
                        const SizedBox(height: 12),
                        TextField(
                          controller: _totpCodeCtrl,
                          keyboardType: TextInputType.number,
                          maxLength: 6,
                          decoration: const InputDecoration(
                            counterText: '',
                            labelText: '6-Digit Code',
                          ),
                        ),
                        const SizedBox(height: 10),
                        ElevatedButton(
                          style: ElevatedButton.styleFrom(
                            backgroundColor: AppColors.accent,
                            foregroundColor: AppColors.primary,
                          ),
                          onPressed: _totpBusy ? null : _confirmTotpSetup,
                          child: Text(_totpBusy ? 'Verifying...' : 'Verify & Enable'),
                        ),
                      ],
                    )
                  else
                    ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.accent,
                        foregroundColor: AppColors.primary,
                      ),
                      onPressed: _totpBusy ? null : _startTotpSetup,
                      child: Text(_totpBusy ? 'Preparing...' : 'Enable 2FA'),
                    ),
                ],
              ),
            ),
        ],
      ),
    );
  }
}
