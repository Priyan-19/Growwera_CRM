import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';
import 'dart:io';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

class CommunicationScreen extends ConsumerStatefulWidget {
  const CommunicationScreen({super.key});

  @override
  ConsumerState<CommunicationScreen> createState() => _CommunicationScreenState();
}

class _CommunicationScreenState extends ConsumerState<CommunicationScreen> {
  List<Map<String, dynamic>> _activities = [];
  List<Map<String, dynamic>> _documents = [];
  final _subjectCtrl = TextEditingController();
  String _activityType = 'CALL';
  bool _loading = true;
  String? _error;
  String? _notice;

  @override
  void initState() {
    super.initState();
    _loadAll();
  }

  @override
  void dispose() {
    _subjectCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadAll() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final client = ref.read(apiClientProvider);
      final res = await Future.wait([
        client.request('/communication/activities/'),
        client.request('/documents/'),
      ]);
      if (!mounted) return;
      setState(() {
        _activities = ((res[0] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _documents = ((res[1] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _logActivity() async {
    final subject = _subjectCtrl.text.trim();
    if (subject.isEmpty) return;
    setState(() {
      _error = null;
      _notice = null;
    });
    try {
      await ref.read(apiClientProvider).request(
        '/communication/activities/',
        method: 'POST',
        data: {'activity_type': _activityType, 'subject': subject},
      );
      _subjectCtrl.clear();
      await _loadAll();
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    }
  }

  Future<void> _uploadDocument() async {
    final picked = await FilePicker.platform.pickFiles();
    if (picked == null || picked.files.single.path == null) return;
    final f = picked.files.single;
    setState(() {
      _error = null;
      _notice = null;
    });
    try {
      await ref.read(apiClientProvider).uploadMultipart('/documents/', f.path!, f.name);
      setState(() => _notice = 'Uploaded ${f.name}');
      await _loadAll();
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    }
  }

  Future<void> _downloadDocument(String id, String fileName) async {
    try {
      final bytes =
          await ref.read(apiClientProvider).downloadBytes('/documents/$id/download/');
      final dir = await getApplicationDocumentsDirectory();
      final out = File('${dir.path}${Platform.pathSeparator}$fileName');
      await out.writeAsBytes(bytes);
      if (mounted) {
        setState(() => _notice = 'Saved to ${out.path}');
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  @override
  Widget build(BuildContext context) {
    return RefreshIndicator(
      onRefresh: _loadAll,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('Communication & Documents', style: Theme.of(context).textTheme.headlineMedium),
          const SizedBox(height: 4),
          Text(
            'Client interactions, follow-ups, and file storage',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 14),
          if (_error != null) ...[
            StatusBanner(message: _error!),
            const SizedBox(height: 10),
          ],
          if (_notice != null) ...[
            StatusBanner(message: _notice!, isError: false),
            const SizedBox(height: 10),
          ],
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('Log Activity', style: Theme.of(context).textTheme.titleMedium),
                const SizedBox(height: 10),
                DropdownButtonFormField<String>(
                  initialValue: _activityType,
                  decoration: const InputDecoration(labelText: 'Activity Type'),
                  items: const ['CALL', 'EMAIL', 'MEETING', 'NOTE', 'FOLLOW_UP']
                      .map((t) => DropdownMenuItem(value: t, child: Text(formatLabel(t))))
                      .toList(),
                  onChanged: (v) => setState(() => _activityType = v ?? 'CALL'),
                ),
                const SizedBox(height: 10),
                TextField(
                  controller: _subjectCtrl,
                  decoration: const InputDecoration(hintText: 'Activity summary *'),
                ),
                const SizedBox(height: 12),
                ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.accent,
                    foregroundColor: AppColors.primary,
                  ),
                  onPressed: _logActivity,
                  child: const Text('Log Activity'),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          Text('Recent Activities (${_activities.length})',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          if (_loading)
            const LoadingListPlaceholder(count: 2)
          else if (_activities.isEmpty)
            const EmptyState(message: 'No activities logged yet.')
          else
            ..._activities.map((a) => Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: AppCard(
                    child: Row(
                      children: [
                        Expanded(
                          child: Text(
                            a['subject']?.toString() ?? '',
                            style: const TextStyle(fontSize: 13.5, fontWeight: FontWeight.w500),
                          ),
                        ),
                        const SizedBox(width: 8),
                        AppBadge(label: a['activity_type']?.toString() ?? ''),
                      ],
                    ),
                  ),
                )),
          const SizedBox(height: 16),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Documents (${_documents.length})',
                  style: Theme.of(context).textTheme.titleMedium),
              OutlinedButton.icon(
                onPressed: _uploadDocument,
                icon: const Icon(Icons.upload_file_outlined, size: 17),
                label: const Text('Upload'),
              ),
            ],
          ),
          const SizedBox(height: 8),
          if (!_loading && _documents.isEmpty)
            const EmptyState(message: 'No documents uploaded yet.')
          else
            ..._documents.map((d) => Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: AppCard(
                    child: Row(
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                d['file_name']?.toString() ?? '',
                                style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
                              ),
                              Text(
                                '${d['file_size_bytes']} bytes',
                                style: const TextStyle(
                                  fontSize: 11.5,
                                  color: AppColors.onSurfaceVariant,
                                ),
                              ),
                            ],
                          ),
                        ),
                        OutlinedButton(
                          onPressed: () => _downloadDocument(
                            d['id'].toString(),
                            d['file_name']?.toString() ?? 'file',
                          ),
                          child: const Text('Download'),
                        ),
                      ],
                    ),
                  ),
                )),
        ],
      ),
    );
  }
}
