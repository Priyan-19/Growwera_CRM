import 'dart:io';

import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

const _reportTypes = [
  ('lead-sources', 'Lead Sources'),
  ('sales-pipeline', 'Sales Pipeline'),
  ('monthly-revenue', 'Monthly Revenue'),
  ('revenue-by-customer', 'Revenue by Customer'),
  ('expenses', 'Expenses by Category'),
  ('outstanding-payments', 'Outstanding Payments'),
  ('project-completion', 'Project Completion'),
  ('renewals', 'Upcoming Renewals'),
];

class ReportsScreen extends ConsumerStatefulWidget {
  const ReportsScreen({super.key});

  @override
  ConsumerState<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends ConsumerState<ReportsScreen> {
  String _selected = 'outstanding-payments';
  List<Map<String, dynamic>> _rows = [];
  bool _loading = true;
  String? _error;
  String? _notice;

  static const _colors = [
    AppColors.primary,
    AppColors.accent,
    AppColors.success,
    Color(0xFF0284C7),
    AppColors.muted,
    AppColors.error,
  ];

  @override
  void initState() {
    super.initState();
    _loadReport();
  }

  Future<void> _loadReport() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final res = await ref.read(apiClientProvider).request('/reports/$_selected/');
      if (!mounted) return;
      setState(() {
        _rows = ((res as Map)['rows'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _exportCsv() async {
    try {
      final bytes = await ref
          .read(apiClientProvider)
          .downloadBytes('/reports/$_selected/?export=csv');
      final dir = await getApplicationDocumentsDirectory();
      final out = File('${dir.path}${Platform.pathSeparator}$_selected.csv');
      await out.writeAsBytes(bytes);
      if (mounted) setState(() => _notice = 'CSV saved to ${out.path}');
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    }
  }

  @override
  Widget build(BuildContext context) {
    return RefreshIndicator(
      onRefresh: _loadReport,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Reports & Analytics', style: Theme.of(context).textTheme.headlineMedium),
                    const SizedBox(height: 2),
                    Text(
                      'Operational & financial reports with CSV export',
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
              ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.accent,
                  foregroundColor: AppColors.primary,
                ),
                onPressed: _exportCsv,
                child: const Text('Export CSV'),
              ),
            ],
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            initialValue: _selected,
            decoration: const InputDecoration(labelText: 'Report Type'),
            items: _reportTypes
                .map((r) => DropdownMenuItem(value: r.$1, child: Text(r.$2)))
                .toList(),
            onChanged: (v) {
              if (v != null) {
                setState(() => _selected = v);
                _loadReport();
              }
            },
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
          if (_loading)
            const LoadingListPlaceholder()
          else if (_rows.isEmpty)
            const EmptyState(message: 'No data available for this report.')
          else ...[
            _buildChartCard(),
            const SizedBox(height: 14),
            ..._rows.map((r) => Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: AppCard(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: r.entries.map((entry) {
                        final raw = entry.value?.toString() ?? '—';
                        final display = RegExp(r'^[A-Z0-9]+(_[A-Z0-9]+)+$').hasMatch(raw)
                            ? formatLabel(raw)
                            : raw;
                        return Padding(
                          padding: const EdgeInsets.only(bottom: 4),
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Text(
                                formatLabel(entry.key.toUpperCase()),
                                style: const TextStyle(
                                  fontSize: 12,
                                  color: AppColors.onSurfaceVariant,
                                ),
                              ),
                              Text(
                                display,
                                style: const TextStyle(
                                  fontSize: 13,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ],
                          ),
                        );
                      }).toList(),
                    ),
                  ),
                )),
          ],
        ],
      ),
    );
  }

  Widget _buildChartCard() {
    if (_selected == 'lead-sources' || _selected == 'expenses' || _selected == 'project-completion') {
      final nameKey = _selected == 'lead-sources'
          ? 'source'
          : _selected == 'expenses'
              ? 'category'
              : 'status';
      final valKey = _selected == 'expenses' ? 'total_amount' : 'count';
      return AppCard(
        child: SizedBox(
          height: 180,
          child: PieChart(
            PieChartData(
              centerSpaceRadius: 36,
              sectionsSpace: 2,
              sections: List.generate(_rows.length, (i) {
                final val = double.tryParse(_rows[i][valKey]?.toString() ?? '0') ?? 0;
                return PieChartSectionData(
                  value: val <= 0 ? 1 : val,
                  color: _colors[i % _colors.length],
                  radius: 34,
                  title: _rows[i][nameKey]?.toString() ?? '',
                  titleStyle: const TextStyle(
                    fontSize: 10,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                );
              }),
            ),
          ),
        ),
      );
    }

    final valKey = _selected == 'monthly-revenue' || _selected == 'revenue-by-customer'
        ? 'invoiced'
        : _selected == 'sales-pipeline'
            ? 'total_value'
            : _selected == 'outstanding-payments'
                ? 'balance_due'
                : 'agreed_price';

    return AppCard(
      child: SizedBox(
        height: 180,
        child: BarChart(
          BarChartData(
            gridData: FlGridData(
              show: true,
              drawVerticalLine: false,
              getDrawingHorizontalLine: (_) =>
                  const FlLine(color: AppColors.outlineVariant, strokeWidth: 1),
            ),
            borderData: FlBorderData(show: false),
            titlesData: const FlTitlesData(
              topTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
              rightTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
              bottomTitles: AxisTitles(sideTitles: SideTitles(showTitles: false)),
            ),
            barGroups: List.generate(_rows.length, (i) {
              final y = double.tryParse(_rows[i][valKey]?.toString() ?? '0') ?? 0;
              return BarChartGroupData(
                x: i,
                barRods: [
                  BarChartRodData(
                    toY: y,
                    width: 18,
                    color: AppColors.primary,
                    borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
                  ),
                ],
              );
            }),
          ),
        ),
      ),
    );
  }
}
