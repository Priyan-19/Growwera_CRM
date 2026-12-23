import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

class FinanceScreen extends ConsumerStatefulWidget {
  const FinanceScreen({super.key});

  @override
  ConsumerState<FinanceScreen> createState() => _FinanceScreenState();
}

class _FinanceScreenState extends ConsumerState<FinanceScreen> {
  List<Map<String, dynamic>> _invoices = [];
  List<Map<String, dynamic>> _payments = [];
  List<Map<String, dynamic>> _customers = [];
  int _tab = 0;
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
        client.request('/finance/invoices/'),
        client.request('/finance/payments/'),
        client.request('/customers/'),
      ]);
      if (!mounted) return;
      setState(() {
        _invoices = ((res[0] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _payments = ((res[1] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _customers = ((res[2] as Map)['results'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _issueInvoice(String id) async {
    try {
      await ref.read(apiClientProvider).request('/finance/invoices/$id/issue/', method: 'POST');
      await _loadAll();
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  void _openCreateInvoiceSheet() {
    if (_customers.isEmpty) {
      setState(() => _error = 'Create a customer first before creating an invoice.');
      return;
    }
    final descCtrl = TextEditingController();
    final priceCtrl = TextEditingController();
    final taxCtrl = TextEditingController(text: '18.00');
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
                Text('Create Invoice', style: Theme.of(ctx).textTheme.titleLarge),
                const SizedBox(height: 14),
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
                const SizedBox(height: 12),
                TextFormField(
                  controller: descCtrl,
                  decoration: const InputDecoration(labelText: 'Line Item Description *'),
                  validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: TextFormField(
                        controller: priceCtrl,
                        keyboardType: TextInputType.number,
                        decoration: const InputDecoration(labelText: 'Unit Price (INR) *'),
                        validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: TextFormField(
                        controller: taxCtrl,
                        keyboardType: TextInputType.number,
                        decoration: const InputDecoration(labelText: 'Tax %'),
                      ),
                    ),
                  ],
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
                        '/finance/invoices/',
                        method: 'POST',
                        data: {
                          'customer': customerId,
                          'items_input': [
                            {
                              'description': descCtrl.text.trim(),
                              'quantity': '1.00',
                              'unit_price': priceCtrl.text.trim(),
                              'tax_rate_snapshot':
                                  taxCtrl.text.trim().isEmpty ? '0.00' : taxCtrl.text.trim(),
                            },
                          ],
                        },
                      );
                      if (ctx.mounted) Navigator.pop(ctx);
                      await _loadAll();
                    } on ApiException catch (e) {
                      if (mounted) setState(() => _error = e.message);
                    }
                  },
                  child: const Text('Create Draft'),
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
        onPressed: _openCreateInvoiceSheet,
        icon: const Icon(Icons.add),
        label: const Text('New Invoice'),
      ),
      body: RefreshIndicator(
        onRefresh: _loadAll,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
          children: [
            Text('Finance & Billing', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 4),
            Text(
              'Invoices, GST line items, and payments',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            SegmentedButton<int>(
              segments: [
                ButtonSegment(value: 0, label: Text('Invoices (${_invoices.length})')),
                ButtonSegment(value: 1, label: Text('Payments (${_payments.length})')),
              ],
              selected: {_tab},
              onSelectionChanged: (s) => setState(() => _tab = s.first),
            ),
            const SizedBox(height: 14),
            if (_error != null) ...[
              StatusBanner(message: _error!),
              const SizedBox(height: 12),
            ],
            if (_loading)
              const LoadingListPlaceholder()
            else if (_tab == 0)
              _invoices.isEmpty
                  ? const EmptyState(message: 'No invoices created yet.')
                  : Column(
                      children: _invoices.map((inv) {
                        final status = inv['status']?.toString() ?? '';
                        return Padding(
                          padding: const EdgeInsets.only(bottom: 10),
                          child: AppCard(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  children: [
                                    Expanded(
                                      child: Text(
                                        '${inv['invoice_number']} • ${inv['customer_name']}',
                                        style: const TextStyle(
                                          fontWeight: FontWeight.w700,
                                          fontSize: 14,
                                        ),
                                      ),
                                    ),
                                    AppBadge(
                                      label: status,
                                      tone: status == 'PAID'
                                          ? AppBadgeTone.success
                                          : status == 'OVERDUE'
                                              ? AppBadgeTone.destructive
                                              : AppBadgeTone.warning,
                                    ),
                                  ],
                                ),
                                const SizedBox(height: 8),
                                Row(
                                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                  children: [
                                    Text(
                                      'Total: ${formatCurrencyInr(inv['total_amount'])} • Due: ${formatCurrencyInr(inv['balance_due'])}',
                                      style: const TextStyle(
                                        fontSize: 12.5,
                                        color: AppColors.onSurfaceVariant,
                                      ),
                                    ),
                                    if (status == 'DRAFT')
                                      ElevatedButton(
                                        style: ElevatedButton.styleFrom(
                                          backgroundColor: AppColors.accent,
                                          foregroundColor: AppColors.primary,
                                          minimumSize: const Size(0, 32),
                                          padding: const EdgeInsets.symmetric(horizontal: 12),
                                        ),
                                        onPressed: () => _issueInvoice(inv['id'].toString()),
                                        child: const Text('Issue', style: TextStyle(fontSize: 12)),
                                      ),
                                  ],
                                ),
                              ],
                            ),
                          ),
                        );
                      }).toList(),
                    )
            else
              _payments.isEmpty
                  ? const EmptyState(message: 'No payments recorded yet.')
                  : Column(
                      children: _payments.map((p) => Padding(
                            padding: const EdgeInsets.only(bottom: 10),
                            child: AppCard(
                              child: Row(
                                children: [
                                  Expanded(
                                    child: Column(
                                      crossAxisAlignment: CrossAxisAlignment.start,
                                      children: [
                                        Text(
                                          '${p['payment_number']} • ${p['customer_name']}',
                                          style: const TextStyle(
                                            fontWeight: FontWeight.w700,
                                            fontSize: 14,
                                          ),
                                        ),
                                        const SizedBox(height: 2),
                                        Text(
                                          '${formatLabel(p['payment_method']?.toString())} • ${formatDateShort(p['payment_date']?.toString())}',
                                          style: const TextStyle(
                                            fontSize: 12,
                                            color: AppColors.onSurfaceVariant,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                  Text(
                                    formatCurrencyInr(p['amount']),
                                    style: const TextStyle(
                                      fontWeight: FontWeight.w700,
                                      fontSize: 14,
                                      color: AppColors.success,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          )).toList(),
                    ),
          ],
        ),
      ),
    );
  }
}
