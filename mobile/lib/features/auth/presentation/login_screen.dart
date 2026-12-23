import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:go_router/go_router.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../shared/widgets/app_widgets.dart';
import '../data/auth_models.dart';
import 'auth_controller.dart';

enum _LoginPhase { credentials, totpVerify, totpSetup }

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailCtrl = TextEditingController();
  final _passwordCtrl = TextEditingController();
  final _totpCtrl = TextEditingController();

  _LoginPhase _phase = _LoginPhase.credentials;
  bool _showPassword = false;
  bool _submitting = false;
  bool _copiedSecret = false;
  String? _error;
  String _challengeToken = '';
  TotpSetupPayload? _setupData;

  @override
  void dispose() {
    _emailCtrl.dispose();
    _passwordCtrl.dispose();
    _totpCtrl.dispose();
    super.dispose();
  }

  Future<void> _submitCredentials() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;
    setState(() {
      _error = null;
      _submitting = true;
    });
    try {
      final res = await ref
          .read(authProvider.notifier)
          .login(_emailCtrl.text, _passwordCtrl.text);
      if (!mounted) return;
      if (res.status == LoginStepStatus.authenticated) {
        context.go('/');
        return;
      }
      _challengeToken = res.challengeToken ?? '';
      _totpCtrl.clear();
      if (res.status == LoginStepStatus.totpSetupRequired) {
        final setup =
            await ref.read(authProvider.notifier).initTotpSetup(_challengeToken);
        if (!mounted) return;
        setState(() {
          _setupData = setup;
          _phase = _LoginPhase.totpSetup;
        });
      } else {
        setState(() => _phase = _LoginPhase.totpVerify);
      }
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    } catch (e) {
      setState(() => _error = 'Unable to sign in. Check your connection.');
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  Future<void> _submitTotp() async {
    final code = _totpCtrl.text.trim();
    if (code.length != 6) {
      setState(() => _error = 'Enter a valid 6-digit authenticator code.');
      return;
    }
    setState(() {
      _error = null;
      _submitting = true;
    });
    try {
      if (_phase == _LoginPhase.totpSetup) {
        await ref
            .read(authProvider.notifier)
            .confirmTotpSetup(code, _challengeToken);
      } else {
        await ref
            .read(authProvider.notifier)
            .verifyTotpLogin(_challengeToken, code);
      }
      if (!mounted) return;
      context.go('/');
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    } catch (_) {
      setState(() => _error = 'Invalid authenticator code.');
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  Future<void> _copySecret() async {
    final secret = _setupData?.secret;
    if (secret == null || secret.isEmpty) return;
    await Clipboard.setData(ClipboardData(text: secret));
    setState(() => _copiedSecret = true);
    await Future<void>.delayed(const Duration(seconds: 2));
    if (mounted) setState(() => _copiedSecret = false);
  }

  void _resetToCredentials() {
    setState(() {
      _phase = _LoginPhase.credentials;
      _challengeToken = '';
      _totpCtrl.clear();
      _setupData = null;
      _copiedSecret = false;
      _error = null;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.surface,
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(20),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 460),
              child: Container(
                decoration: BoxDecoration(
                  color: AppColors.surfaceLowest,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(color: AppColors.outlineVariant),
                  boxShadow: [
                    BoxShadow(
                      color: AppColors.primary.withValues(alpha: 0.08),
                      blurRadius: 30,
                      offset: const Offset(0, 14),
                    ),
                  ],
                ),
                clipBehavior: Clip.antiAlias,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // Navy brand header matching web login panel
                    Container(
                      color: AppColors.primary,
                      padding: const EdgeInsets.symmetric(
                        vertical: 28,
                        horizontal: 24,
                      ),
                      child: Column(
                        children: [
                          Image.asset(
                            'assets/logos/growera_logo.png',
                            height: 48,
                            fit: BoxFit.contain,
                          ),
                          const SizedBox(height: 8),
                          Text(
                            'Agency CRM',
                            style: Theme.of(context)
                                .textTheme
                                .headlineMedium
                                ?.copyWith(
                                  fontSize: 26,
                                  fontWeight: FontWeight.w800,
                                  color: const Color(0xFFE2E8F0),
                                ),
                          ),
                        ],
                      ),
                    ),
                    // Gold accent bar
                    Container(height: 3, color: AppColors.accent),
                    Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Text(
                            switch (_phase) {
                              _LoginPhase.credentials => 'Sign in to your account',
                              _LoginPhase.totpVerify => 'Two-factor authentication',
                              _LoginPhase.totpSetup => 'Set up authenticator app',
                            },
                            style: Theme.of(context).textTheme.headlineMedium,
                          ),
                          const SizedBox(height: 6),
                          Text(
                            switch (_phase) {
                              _LoginPhase.credentials =>
                                'Enter your work email and password to continue.',
                              _LoginPhase.totpVerify =>
                                'Enter the 6-digit code from your authenticator app.',
                              _LoginPhase.totpSetup =>
                                'Scan the QR code with Google Authenticator or Authy, then enter the 6-digit code below.',
                            },
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                          if (_error != null) ...[
                            const SizedBox(height: 16),
                            StatusBanner(message: _error!),
                          ],
                          const SizedBox(height: 20),
                          if (_phase == _LoginPhase.credentials)
                            Form(
                              key: _formKey,
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: [
                                  const Text(
                                    'Work Email',
                                    style: TextStyle(
                                      fontSize: 12,
                                      fontWeight: FontWeight.w600,
                                      color: AppColors.onSurface,
                                    ),
                                  ),
                                  const SizedBox(height: 6),
                                  TextFormField(
                                    controller: _emailCtrl,
                                    keyboardType: TextInputType.emailAddress,
                                    autofillHints: const [AutofillHints.email],
                                    decoration: const InputDecoration(
                                      hintText: 'name@company.in',
                                      prefixIcon: Icon(Icons.mail_outline, size: 19),
                                    ),
                                    validator: (v) =>
                                        (v == null || !v.contains('@'))
                                            ? 'Enter a valid email address'
                                            : null,
                                  ),
                                  const SizedBox(height: 16),
                                  const Text(
                                    'Password',
                                    style: TextStyle(
                                      fontSize: 12,
                                      fontWeight: FontWeight.w600,
                                      color: AppColors.onSurface,
                                    ),
                                  ),
                                  const SizedBox(height: 6),
                                  TextFormField(
                                    controller: _passwordCtrl,
                                    obscureText: !_showPassword,
                                    autofillHints: const [AutofillHints.password],
                                    decoration: InputDecoration(
                                      prefixIcon:
                                          const Icon(Icons.lock_outline, size: 19),
                                      suffixIcon: IconButton(
                                        tooltip: 'Toggle visibility',
                                        onPressed: () => setState(
                                          () => _showPassword = !_showPassword,
                                        ),
                                        icon: Icon(
                                          _showPassword
                                              ? Icons.visibility_off_outlined
                                              : Icons.visibility_outlined,
                                          size: 19,
                                        ),
                                      ),
                                    ),
                                    validator: (v) =>
                                        (v == null || v.isEmpty)
                                            ? 'Password is required'
                                            : null,
                                  ),
                                  const SizedBox(height: 22),
                                  ElevatedButton.icon(
                                    onPressed:
                                        _submitting ? null : _submitCredentials,
                                    icon: _submitting
                                        ? const SizedBox(
                                            width: 16,
                                            height: 16,
                                            child: CircularProgressIndicator(
                                              strokeWidth: 2,
                                              color: AppColors.onPrimary,
                                            ),
                                          )
                                        : const Icon(Icons.arrow_forward, size: 18),
                                    label: Text(
                                      _submitting ? 'Signing in...' : 'Sign in',
                                    ),
                                  ),
                                ],
                              ),
                            )
                          else
                            Column(
                              crossAxisAlignment: CrossAxisAlignment.stretch,
                              children: [
                                if (_phase == _LoginPhase.totpSetup &&
                                    _setupData != null) ...[
                                  Container(
                                    padding: const EdgeInsets.all(14),
                                    decoration: BoxDecoration(
                                      color: AppColors.surface,
                                      borderRadius: BorderRadius.circular(10),
                                      border: Border.all(
                                        color: AppColors.outlineVariant,
                                      ),
                                    ),
                                    child: Column(
                                      children: [
                                        Container(
                                          padding: const EdgeInsets.all(8),
                                          decoration: BoxDecoration(
                                            color: AppColors.surfaceLowest,
                                            borderRadius: BorderRadius.circular(8),
                                            border: Border.all(
                                              color: AppColors.outlineVariant,
                                            ),
                                          ),
                                          child: SvgPicture.string(
                                            _setupData!.qrSvg,
                                            width: 140,
                                            height: 140,
                                          ),
                                        ),
                                        const SizedBox(height: 12),
                                        const Text(
                                          'MANUAL ENTRY KEY',
                                          style: TextStyle(
                                            fontSize: 10.5,
                                            fontWeight: FontWeight.w700,
                                            color: AppColors.onSurfaceVariant,
                                            letterSpacing: 0.7,
                                          ),
                                        ),
                                        const SizedBox(height: 6),
                                        SelectableText(
                                          _setupData!.secret,
                                          textAlign: TextAlign.center,
                                          style: const TextStyle(
                                            fontFamily: 'monospace',
                                            fontSize: 12,
                                            fontWeight: FontWeight.w600,
                                          ),
                                        ),
                                        const SizedBox(height: 8),
                                        OutlinedButton.icon(
                                          onPressed: _copySecret,
                                          icon: Icon(
                                            _copiedSecret
                                                ? Icons.check
                                                : Icons.copy_outlined,
                                            size: 16,
                                            color: _copiedSecret
                                                ? AppColors.success
                                                : AppColors.onSurface,
                                          ),
                                          label: Text(
                                            _copiedSecret ? 'Copied key' : 'Copy key',
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                  const SizedBox(height: 16),
                                ],
                                const Text(
                                  'Authenticator Code',
                                  style: TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.w600,
                                    color: AppColors.onSurface,
                                  ),
                                ),
                                const SizedBox(height: 6),
                                TextField(
                                  controller: _totpCtrl,
                                  keyboardType: TextInputType.number,
                                  maxLength: 6,
                                  autofillHints: const [AutofillHints.oneTimeCode],
                                  inputFormatters: [
                                    FilteringTextInputFormatter.digitsOnly,
                                  ],
                                  style: const TextStyle(
                                    fontFamily: 'monospace',
                                    fontSize: 18,
                                    fontWeight: FontWeight.w700,
                                    letterSpacing: 6,
                                  ),
                                  decoration: const InputDecoration(
                                    counterText: '',
                                    hintText: '000000',
                                    prefixIcon: Icon(Icons.key_outlined, size: 19),
                                  ),
                                ),
                                const SizedBox(height: 18),
                                ElevatedButton(
                                  onPressed: _submitting ? null : _submitTotp,
                                  child: Text(
                                    _submitting
                                        ? 'Verifying...'
                                        : _phase == _LoginPhase.totpSetup
                                            ? 'Enable 2FA & Sign in'
                                            : 'Verify & Sign in',
                                  ),
                                ),
                                const SizedBox(height: 8),
                                TextButton.icon(
                                  onPressed: _resetToCredentials,
                                  icon: const Icon(Icons.arrow_back, size: 16),
                                  label: const Text('Back to sign in'),
                                ),
                              ],
                            ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
