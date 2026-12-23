import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:url_launcher/url_launcher.dart';

import '../config/env.dart';
import '../network/api_client.dart';
import '../theme/app_theme.dart';

final appUpdateServiceProvider = Provider<AppUpdateService>((ref) {
  return AppUpdateService(ref.watch(apiClientProvider));
});

class AppUpdateService {
  AppUpdateService(this._client);

  final ApiClient _client;
  bool _checkedThisSession = false;

  Future<void> checkForUpdate(BuildContext context) async {
    if (kIsWeb || _checkedThisSession) return;
    _checkedThisSession = true;

    try {
      final platform = defaultTargetPlatform == TargetPlatform.iOS ? 'ios' : 'android';
      final res = await _client.request(
        '/app-version/',
        queryParameters: {'platform': platform},
      );
      if (res is! Map) return;

      final data = Map<String, dynamic>.from(res);
      final latestBuild = (data['latest_build'] as num?)?.toInt() ?? 0;
      final minSupportedBuild = (data['min_supported_build'] as num?)?.toInt() ?? 1;
      final forceUpdate = data['force_update'] == true;
      final latestVersion = data['latest_version']?.toString() ?? '';
      final downloadUrl = data['download_url']?.toString() ?? '';
      final releaseNotes = data['release_notes']?.toString() ?? '';

      if (downloadUrl.isEmpty || latestBuild <= 0) return;

      const currentBuild = AppConfig.appBuildNumber;
      if (latestBuild <= currentBuild) return;

      final isMandatory = forceUpdate || currentBuild < minSupportedBuild;
      if (!context.mounted) return;

      await showDialog<void>(
        context: context,
        barrierDismissible: !isMandatory,
        builder: (ctx) => PopScope(
          canPop: !isMandatory,
          child: AlertDialog(
            backgroundColor: AppColors.surfaceLowest,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
            title: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: AppColors.secondaryContainer,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Icon(
                    Icons.system_update_outlined,
                    color: AppColors.secondary,
                    size: 20,
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Update Available',
                        style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                      ),
                      Text(
                        'v$latestVersion (Build $latestBuild)',
                        style: const TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w500,
                          color: AppColors.onSurfaceVariant,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            content: Text(
              releaseNotes.isNotEmpty
                  ? releaseNotes
                  : 'A new version of Growwera CRM is ready to install.',
              style: const TextStyle(fontSize: 13.5, color: AppColors.onSurfaceVariant),
            ),
            actions: [
              if (!isMandatory)
                TextButton(
                  onPressed: () => Navigator.of(ctx).pop(),
                  child: const Text('Later'),
                ),
              ElevatedButton.icon(
                onPressed: () async {
                  final uri = Uri.tryParse(downloadUrl);
                  if (uri != null) {
                    await launchUrl(uri, mode: LaunchMode.externalApplication);
                  }
                  if (!isMandatory && ctx.mounted) {
                    Navigator.of(ctx).pop();
                  }
                },
                icon: const Icon(Icons.download_outlined, size: 18),
                label: const Text('Update Now'),
              ),
            ],
          ),
        ),
      );
    } catch (_) {
      // Non-blocking: ignore update check errors offline or when unconfigured.
    }
  }
}
