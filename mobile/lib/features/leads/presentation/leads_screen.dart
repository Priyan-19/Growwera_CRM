import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

const _leadStatuses = [
  'NEW',
  'CONTACTED',
  'QUALIFIED',
  'PROPOSAL_SENT',
  'NEGOTIATION',
  'WON',
  'LOST',
];

class LeadsScreen extends ConsumerStatefulWidget {
  const LeadsScreen({super.key});

  @override
  ConsumerState<LeadsScreen> createState() => _LeadsScreenState();
}

class _LeadsScreenState extends ConsumerState<LeadsScreen> {
  List<Map<String, dynamic>> _leads = [];
  String _search = '';
  String _statusFilter = '';
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadLeads();
  }

  Future<void> _loadLeads() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final qp = <String, dynamic>{};
      if (_search.trim().isNotEmpty) qp['search'] = _search.trim();
      if (_statusFilter.isNotEmpty) qp['status'] = _statusFilter;
      final res = await ref.read(apiClientProvider).request('/leads/', queryParameters: qp);
      if (!mounted) return;
      setState(() {
        _leads = ((res as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _updateStatus(String id, String newStatus) async {
    try {
      await ref
          .read(apiClientProvider)
          .request('/leads/$id/', method: 'PATCH', data: {'status': newStatus});
      await _loadLeads();
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  Future<void> _convertLead(String id) async {
    try {
      await ref.read(apiClientProvider).request('/leads/$id/convert/', method: 'POST', data: {});
      if (mounted) Navigator.of(context).pop();
      await _loadLeads();
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  void _openCreateSheet() {
    final nameCtrl = TextEditingController();
    final companyCtrl = TextEditingController();
    final emailCtrl = TextEditingController();
    final phoneCtrl = TextEditingController();
    final budgetCtrl = TextEditingController();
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
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text('Create Lead', style: Theme.of(ctx).textTheme.titleLarge),
                const SizedBox(height: 14),
                TextFormField(
                  controller: nameCtrl,
                  decoration: const InputDecoration(labelText: 'Contact Name *'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: companyCtrl,
                  decoration: const InputDecoration(labelText: 'Company Name'),
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: emailCtrl,
                  keyboardType: TextInputType.emailAddress,
                  decoration: const InputDecoration(labelText: 'Email'),
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: phoneCtrl,
                  keyboardType: TextInputType.phone,
                  decoration: const InputDecoration(labelText: 'Phone'),
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: budgetCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Expected Budget (INR)'),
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
                        '/leads/',
                        method: 'POST',
                        data: {
                          'name': nameCtrl.text.trim(),
                          'company_name': companyCtrl.text.trim(),
                          'email': emailCtrl.text.trim(),
                          'phone': phoneCtrl.text.trim(),
                          'expected_budget':
                              budgetCtrl.text.trim().isEmpty ? null : budgetCtrl.text.trim(),
                        },
                      );
                      if (ctx.mounted) Navigator.pop(ctx);
                      await _loadLeads();
                    } on ApiException catch (e) {
                      if (mounted) setState(() => _error = e.message);
                    }
                  },
                  child: const Text('Save Lead'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _openLeadDetail(Map<String, dynamic> lead) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: AppColors.surfaceLowest,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (ctx) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          '${formatLabel(lead['priority']?.toString())} • ${formatLabel(lead['status']?.toString())}',
                          style: const TextStyle(fontSize: 11.5, color: AppColors.onSurfaceVariant),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          lead['name']?.toString() ?? '',
                          style: Theme.of(ctx).textTheme.titleLarge,
                        ),
                        Text(
                          (lead['company_name']?.toString().isNotEmpty ?? false)
                              ? lead['company_name'].toString()
                              : 'Individual',
                          style: const TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant),
                        ),
                      ],
                    ),
                  ),
                  if (lead['converted_customer'] != null)
                    const AppBadge(label: 'Converted', tone: AppBadgeTone.success)
                  else
                    ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.accent,
                        foregroundColor: AppColors.primary,
                      ),
                      onPressed: () => _convertLead(lead['id'].toString()),
                      child: const Text('Convert'),
                    ),
                ],
              ),
              const SizedBox(height: 16),
              const Divider(),
              const SizedBox(height: 12),
              _detailRow('Phone', lead['phone']?.toString() ?? '—'),
              _detailRow('Email', lead['email']?.toString() ?? '—'),
              _detailRow(
                'Est. Budget',
                lead['expected_budget'] != null ? formatCurrencyInr(lead['expected_budget']) : '—',
              ),
              _detailRow('Follow-up', formatDateShort(lead['follow_up_date']?.toString())),
              const SizedBox(height: 12),
              const Text('Update Status', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600)),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: _leadStatuses.map((s) {
                  final active = lead['status'] == s;
                  return ChoiceChip(
                    label: Text(formatLabel(s), style: const TextStyle(fontSize: 11.5)),
                    selected: active,
                    onSelected: (_) {
                      Navigator.pop(ctx);
                      _updateStatus(lead['id'].toString(), s);
                    },
                  );
                }).toList(),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _detailRow(String k, String v) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(k, style: const TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant)),
          Text(
            v.isEmpty ? '—' : v,
            style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
          ),
        ],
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
        onPressed: _openCreateSheet,
        icon: const Icon(Icons.add),
        label: const Text('New Lead'),
      ),
      body: RefreshIndicator(
        onRefresh: _loadLeads,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
          children: [
            Text('Leads Pipeline', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 4),
            Text(
              'Manage prospective clients, follow-ups, and conversions',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    decoration: const InputDecoration(
                      hintText: 'Search lead or company...',
                      prefixIcon: Icon(Icons.search, size: 19),
                    ),
                    onChanged: (v) {
                      _search = v;
                      _loadLeads();
                    },
                  ),
                ),
                const SizedBox(width: 10),
                DropdownButtonHideUnderline(
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 10),
                    decoration: BoxDecoration(
                      color: AppColors.surfaceLowest,
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: AppColors.outlineVariant),
                    ),
                    child: DropdownButton<String>(
                      value: _statusFilter,
                      items: [
                        const DropdownMenuItem(value: '', child: Text('All')),
                        ..._leadStatuses.map(
                          (s) => DropdownMenuItem(value: s, child: Text(formatLabel(s))),
                        ),
                      ],
                      onChanged: (v) {
                        _statusFilter = v ?? '';
                        _loadLeads();
                      },
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),
            if (_error != null) ...[
              StatusBanner(message: _error!),
              const SizedBox(height: 12),
            ],
            if (_loading)
              const LoadingListPlaceholder()
            else if (_leads.isEmpty)
              const EmptyState(message: 'No leads found.')
            else
              ..._leads.map((lead) {
                final status = lead['status']?.toString() ?? 'NEW';
                return Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: AppCard(
                    onTap: () => _openLeadDetail(lead),
                    child: Row(
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                lead['name']?.toString() ?? '',
                                style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
                              ),
                              const SizedBox(height: 2),
                              Text(
                                (lead['company_name']?.toString().isNotEmpty ?? false)
                                    ? lead['company_name'].toString()
                                    : 'Individual',
                                style: const TextStyle(
                                  fontSize: 12.5,
                                  color: AppColors.onSurfaceVariant,
                                ),
                              ),
                              if (lead['expected_budget'] != null) ...[
                                const SizedBox(height: 6),
                                Text(
                                  formatCurrencyInr(lead['expected_budget']),
                                  style: const TextStyle(
                                    fontSize: 12.5,
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                              ],
                            ],
                          ),
                        ),
                        AppBadge(
                          label: status,
                          tone: status == 'WON'
                              ? AppBadgeTone.success
                              : status == 'LOST'
                                  ? AppBadgeTone.destructive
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
