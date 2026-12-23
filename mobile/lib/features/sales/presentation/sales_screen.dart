import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

class SalesScreen extends ConsumerStatefulWidget {
  const SalesScreen({super.key});

  @override
  ConsumerState<SalesScreen> createState() => _SalesScreenState();
}

class _SalesScreenState extends ConsumerState<SalesScreen> {
  List<Map<String, dynamic>> _deals = [];
  List<Map<String, dynamic>> _proposals = [];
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
      final results = await Future.wait([
        client.request('/sales/deals/'),
        client.request('/sales/proposals/'),
      ]);
      if (!mounted) return;
      setState(() {
        _deals = ((results[0] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _proposals = ((results[1] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _acceptProposal(String id) async {
    try {
      await ref.read(apiClientProvider).request('/sales/proposals/$id/accept/', method: 'POST');
      await _loadAll();
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  void _openCreateDealSheet() {
    final titleCtrl = TextEditingController();
    final valueCtrl = TextEditingController();
    final formKey = GlobalKey<FormState>();

    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: AppColors.surfaceLowest,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (ctx) => Padding(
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
              Text('Create Deal', style: Theme.of(ctx).textTheme.titleLarge),
              const SizedBox(height: 14),
              TextFormField(
                controller: titleCtrl,
                decoration: const InputDecoration(labelText: 'Deal Title *'),
                validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: valueCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Expected Value (INR) *'),
                validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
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
                      '/sales/deals/',
                      method: 'POST',
                      data: {
                        'title': titleCtrl.text.trim(),
                        'expected_value': valueCtrl.text.trim(),
                      },
                    );
                    if (ctx.mounted) Navigator.pop(ctx);
                    await _loadAll();
                  } on ApiException catch (e) {
                    if (mounted) setState(() => _error = e.message);
                  }
                },
                child: const Text('Create Deal'),
              ),
            ],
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
        onPressed: _openCreateDealSheet,
        icon: const Icon(Icons.add),
        label: const Text('New Deal'),
      ),
      body: RefreshIndicator(
        onRefresh: _loadAll,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
          children: [
            Text('Sales Pipeline', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 4),
            Text(
              'Deals, proposals, and client acceptance',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            if (_error != null) ...[
              StatusBanner(message: _error!),
              const SizedBox(height: 12),
            ],
            if (_loading)
              const LoadingListPlaceholder()
            else ...[
              Text('Deals (${_deals.length})', style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 10),
              if (_deals.isEmpty)
                const EmptyState(message: 'No deals recorded.')
              else
                ..._deals.map((d) => Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: AppCard(
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    d['title']?.toString() ?? '',
                                    style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                                  ),
                                  const SizedBox(height: 2),
                                  Text(
                                    formatCurrencyInr(d['expected_value']),
                                    style: const TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant),
                                  ),
                                ],
                              ),
                            ),
                            AppBadge(
                              label: d['stage']?.toString() ?? '',
                              tone: d['stage'] == 'WON' ? AppBadgeTone.success : AppBadgeTone.accent,
                            ),
                          ],
                        ),
                      ),
                    )),
              const SizedBox(height: 18),
              Text('Proposals (${_proposals.length})', style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 10),
              if (_proposals.isEmpty)
                const EmptyState(message: 'No proposals created yet.')
              else
                ..._proposals.map((p) {
                  final status = p['status']?.toString() ?? '';
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: AppCard(
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  '${p['title']} (v${p['version']})',
                                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5),
                                ),
                                const SizedBox(height: 2),
                                Text(
                                  'Total: ${formatCurrencyInr(p['total_amount'])}',
                                  style: const TextStyle(fontSize: 12, color: AppColors.onSurfaceVariant),
                                ),
                              ],
                            ),
                          ),
                          AppBadge(
                            label: status,
                            tone: status == 'ACCEPTED' ? AppBadgeTone.success : AppBadgeTone.warning,
                          ),
                          if (status == 'DRAFT' || status == 'SENT') ...[
                            const SizedBox(width: 8),
                            ElevatedButton(
                              style: ElevatedButton.styleFrom(
                                backgroundColor: AppColors.accent,
                                foregroundColor: AppColors.primary,
                                minimumSize: const Size(0, 34),
                                padding: const EdgeInsets.symmetric(horizontal: 12),
                              ),
                              onPressed: () => _acceptProposal(p['id'].toString()),
                              child: const Text('Accept', style: TextStyle(fontSize: 12)),
                            ),
                          ],
                        ],
                      ),
                    ),
                  );
                }),
            ],
          ],
        ),
      ),
    );
  }
}
