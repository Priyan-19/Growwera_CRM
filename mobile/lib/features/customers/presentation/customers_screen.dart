import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

class CustomersScreen extends ConsumerStatefulWidget {
  const CustomersScreen({super.key});

  @override
  ConsumerState<CustomersScreen> createState() => _CustomersScreenState();
}

class _CustomersScreenState extends ConsumerState<CustomersScreen> {
  List<Map<String, dynamic>> _customers = [];
  String _search = '';
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadCustomers();
  }

  Future<void> _loadCustomers() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final qp = _search.trim().isNotEmpty ? {'search': _search.trim()} : null;
      final res =
          await ref.read(apiClientProvider).request('/customers/', queryParameters: qp);
      if (!mounted) return;
      setState(() {
        _customers = ((res as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _openCustomer360(String id) async {
    try {
      final res = await ref.read(apiClientProvider).graphql(
        r'''
        query($id: ID!) {
          customer(id: $id) {
            id name email phone gstin status
            contacts { id firstName lastName email phone isPrimary }
            services { id name status agreedPrice }
            projects { id name status priority }
            invoices { id invoiceNumber status totalAmount balanceDue }
          }
        }
        ''',
        variables: {'id': id},
      );
      final customer = Map<String, dynamic>.from((res['customer'] as Map?) ?? {});
      if (!mounted) return;
      showModalBottomSheet<void>(
        context: context,
        isScrollControlled: true,
        backgroundColor: AppColors.surfaceLowest,
        shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
        ),
        builder: (_) => DraggableScrollableSheet(
          initialChildSize: 0.72,
          minChildSize: 0.45,
          maxChildSize: 0.92,
          expand: false,
          builder: (_, scrollCtrl) => DefaultTabController(
            length: 4,
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 18, 20, 8),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              customer['name']?.toString() ?? '',
                              style: Theme.of(context).textTheme.titleLarge,
                            ),
                            Text(
                              '${customer['email'] ?? '—'} • ${customer['phone'] ?? '—'}',
                              style: const TextStyle(
                                fontSize: 12,
                                color: AppColors.onSurfaceVariant,
                              ),
                            ),
                          ],
                        ),
                      ),
                      AppBadge(
                        label: customer['status']?.toString() ?? 'ACTIVE',
                        tone: AppBadgeTone.success,
                      ),
                    ],
                  ),
                ),
                const TabBar(
                  isScrollable: true,
                  labelColor: AppColors.primary,
                  indicatorColor: AppColors.accent,
                  tabs: [
                    Tab(text: 'Contacts'),
                    Tab(text: 'Services'),
                    Tab(text: 'Projects'),
                    Tab(text: 'Invoices'),
                  ],
                ),
                Expanded(
                  child: TabBarView(
                    children: [
                      _buildSubList(
                        scrollCtrl,
                        customer['contacts'] as List? ?? [],
                        (c) => '${c['firstName']} ${c['lastName']}',
                        (c) => '${c['email']} • ${c['phone']}',
                      ),
                      _buildSubList(
                        scrollCtrl,
                        customer['services'] as List? ?? [],
                        (s) => s['name']?.toString() ?? '',
                        (s) => '${formatLabel(s['status']?.toString())} • ${formatCurrencyInr(s['agreedPrice'])}',
                      ),
                      _buildSubList(
                        scrollCtrl,
                        customer['projects'] as List? ?? [],
                        (p) => p['name']?.toString() ?? '',
                        (p) => '${formatLabel(p['status']?.toString())} • ${formatLabel(p['priority']?.toString())}',
                      ),
                      _buildSubList(
                        scrollCtrl,
                        customer['invoices'] as List? ?? [],
                        (inv) => inv['invoiceNumber']?.toString() ?? '',
                        (inv) => '${formatLabel(inv['status']?.toString())} • Due ${formatCurrencyInr(inv['balanceDue'])}',
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  Widget _buildSubList(
    ScrollController ctrl,
    List<dynamic> items,
    String Function(Map<String, dynamic>) title,
    String Function(Map<String, dynamic>) subtitle,
  ) {
    if (items.isEmpty) {
      return const Center(
        child: Text(
          'No records found.',
          style: TextStyle(fontSize: 13, color: AppColors.onSurfaceVariant),
        ),
      );
    }
    return ListView.separated(
      controller: ctrl,
      padding: const EdgeInsets.all(16),
      itemCount: items.length,
      separatorBuilder: (_, __) => const Divider(height: 16),
      itemBuilder: (_, i) {
        final item = Map<String, dynamic>.from(items[i] as Map);
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title(item), style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5)),
            const SizedBox(height: 2),
            Text(subtitle(item), style: const TextStyle(fontSize: 12, color: AppColors.onSurfaceVariant)),
          ],
        );
      },
    );
  }

  void _openCreateSheet() {
    final nameCtrl = TextEditingController();
    final emailCtrl = TextEditingController();
    final phoneCtrl = TextEditingController();
    final gstinCtrl = TextEditingController();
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
              Text('Create Customer', style: Theme.of(ctx).textTheme.titleLarge),
              const SizedBox(height: 14),
              TextFormField(
                controller: nameCtrl,
                decoration: const InputDecoration(labelText: 'Customer / Company Name *'),
                validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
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
                controller: gstinCtrl,
                decoration: const InputDecoration(labelText: 'GSTIN'),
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
                      '/customers/',
                      method: 'POST',
                      data: {
                        'name': nameCtrl.text.trim(),
                        'email': emailCtrl.text.trim(),
                        'phone': phoneCtrl.text.trim(),
                        'gstin': gstinCtrl.text.trim(),
                      },
                    );
                    if (ctx.mounted) Navigator.pop(ctx);
                    await _loadCustomers();
                  } on ApiException catch (e) {
                    if (mounted) setState(() => _error = e.message);
                  }
                },
                child: const Text('Save Customer'),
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
        onPressed: _openCreateSheet,
        icon: const Icon(Icons.add),
        label: const Text('New Customer'),
      ),
      body: RefreshIndicator(
        onRefresh: _loadCustomers,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
          children: [
            Text('Customer 360', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 4),
            Text(
              'Tap any client to inspect contacts, services, projects, and invoices',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            TextField(
              decoration: const InputDecoration(
                hintText: 'Search customers...',
                prefixIcon: Icon(Icons.search, size: 19),
              ),
              onChanged: (v) {
                _search = v;
                _loadCustomers();
              },
            ),
            const SizedBox(height: 14),
            if (_error != null) ...[
              StatusBanner(message: _error!),
              const SizedBox(height: 12),
            ],
            if (_loading)
              const LoadingListPlaceholder()
            else if (_customers.isEmpty)
              const EmptyState(message: 'No customers found.')
            else
              ..._customers.map((c) => Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: AppCard(
                      onTap: () => _openCustomer360(c['id'].toString()),
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  c['name']?.toString() ?? '',
                                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
                                ),
                                const SizedBox(height: 2),
                                Text(
                                  '${c['email'] ?? '—'} • ${c['phone'] ?? '—'}',
                                  style: const TextStyle(
                                    fontSize: 12,
                                    color: AppColors.onSurfaceVariant,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          AppBadge(
                            label: c['status']?.toString() ?? 'ACTIVE',
                            tone: AppBadgeTone.success,
                          ),
                        ],
                      ),
                    ),
                  )),
          ],
        ),
      ),
    );
  }
}
