import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

class ProjectsScreen extends ConsumerStatefulWidget {
  const ProjectsScreen({super.key});

  @override
  ConsumerState<ProjectsScreen> createState() => _ProjectsScreenState();
}

class _ProjectsScreenState extends ConsumerState<ProjectsScreen> {
  List<Map<String, dynamic>> _projects = [];
  List<Map<String, dynamic>> _customers = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadAll();
  }

  Future<void> _loadAll() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final client = ref.read(apiClientProvider);
      final res = await Future.wait([
        client.request('/projects/'),
        client.request('/customers/'),
      ]);
      if (!mounted) return;
      setState(() {
        _projects = ((res[0] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _customers = ((res[1] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _openMilestonesSheet(Map<String, dynamic> project) {
    final milestones = (project['milestones'] as List? ?? [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: AppColors.surfaceLowest,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (_) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                project['name']?.toString() ?? '',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 2),
              Text(
                'Customer: ${project['customer_name'] ?? '—'} • ${formatLabel(project['status']?.toString())}',
                style: const TextStyle(fontSize: 12, color: AppColors.onSurfaceVariant),
              ),
              const SizedBox(height: 14),
              const Divider(),
              const SizedBox(height: 10),
              if (milestones.isEmpty)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 16),
                  child: Text('No milestones added yet.', style: TextStyle(fontSize: 13)),
                )
              else
                ...milestones.map((m) => Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  m['title']?.toString() ?? '',
                                  style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
                                ),
                                Text(
                                  'Due: ${formatDateShort(m['due_date']?.toString())}',
                                  style: const TextStyle(
                                    fontSize: 12,
                                    color: AppColors.onSurfaceVariant,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          AppBadge(
                            label: m['status']?.toString() ?? '',
                            tone: m['status'] == 'APPROVED'
                                ? AppBadgeTone.success
                                : AppBadgeTone.warning,
                          ),
                        ],
                      ),
                    )),
            ],
          ),
        ),
      ),
    );
  }

  void _openCreateProjectSheet() {
    if (_customers.isEmpty) {
      setState(() => _error = 'Create a customer first before creating a project.');
      return;
    }
    final nameCtrl = TextEditingController();
    var customerId = _customers.first['id'].toString();
    final formKey = GlobalKey<FormState>();

    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: AppColors.surfaceLowest,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setSheet) => Padding(
          padding: EdgeInsets.fromLTRB(
            20,
            20,
            20,
            MediaQuery.of(ctx).viewInsets.bottom + 20,
          ),
          child: Form(
            key: formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('Create Project', style: Theme.of(ctx).textTheme.titleLarge),
                const SizedBox(height: 14),
                TextFormField(
                  controller: nameCtrl,
                  decoration: const InputDecoration(labelText: 'Project Name *'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: customerId,
                  decoration: const InputDecoration(labelText: 'Customer'),
                  items: _customers
                      .map((c) => DropdownMenuItem(
                            value: c['id'].toString(),
                            child: Text(c['name'].toString()),
                          ))
                      .toList(),
                  onChanged: (v) => setSheet(() => customerId = v ?? customerId),
                ),
                const SizedBox(height: 18),
                ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.accent,
                    foregroundColor: AppColors.primary,
                  ),
                  onPressed: () async {
                    if (!(formKey.currentState?.validate() ?? false)) return;
                    try {
                      await ref.read(apiClientProvider).request(
                        '/projects/',
                        method: 'POST',
                        data: {'name': nameCtrl.text.trim(), 'customer': customerId},
                      );
                      if (ctx.mounted) Navigator.pop(ctx);
                      await _loadAll();
                    } on ApiException catch (e) {
                      if (mounted) setState(() => _error = e.message);
                    }
                  },
                  child: const Text('Create Project'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.surface,
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: AppColors.primary,
        foregroundColor: AppColors.onPrimary,
        onPressed: _openCreateProjectSheet,
        icon: const Icon(Icons.add),
        label: const Text('New Project'),
      ),
      body: RefreshIndicator(
        onRefresh: _loadAll,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
          children: [
            Text('Projects & Milestones', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 4),
            Text(
              'Tap any project to inspect milestones and approvals',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            if (_error != null) ...[
              StatusBanner(message: _error!),
              const SizedBox(height: 12),
            ],
            if (_loading)
              const LoadingListPlaceholder()
            else if (_projects.isEmpty)
              const EmptyState(message: 'No projects yet.')
            else
              ..._projects.map((p) {
                final milestones = (p['milestones'] as List? ?? []).length;
                return Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: AppCard(
                    onTap: () => _openMilestonesSheet(p),
                    child: Row(
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                p['name']?.toString() ?? '',
                                style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
                              ),
                              const SizedBox(height: 2),
                              Text(
                                '${p['customer_name'] ?? '—'} • ${formatLabel(p['priority']?.toString())} • $milestones milestones',
                                style: const TextStyle(
                                  fontSize: 12,
                                  color: AppColors.onSurfaceVariant,
                                ),
                              ),
                            ],
                          ),
                        ),
                        AppBadge(
                          label: p['status']?.toString() ?? '',
                          tone: p['status'] == 'COMPLETED'
                              ? AppBadgeTone.success
                              : AppBadgeTone.accent,
                        ),
                      ],
                    ),
                  ),
                );
              }),
          ],
        ),
      ),
    );
  }
}
