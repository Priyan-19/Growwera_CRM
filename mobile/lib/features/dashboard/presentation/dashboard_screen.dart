import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';

class DashboardScreen extends ConsumerStatefulWidget {
  const DashboardScreen({super.key});

  @override
  ConsumerState<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends ConsumerState<DashboardScreen> {
  Map<String, dynamic>? _overview;
  List<Map<String, dynamic>> _monthlyRevenue = [];
  DateTime? _dateFrom;
  DateTime? _dateTo;
  bool _loading = true;
  String? _error;

  static const _chartPalette = [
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
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final qp = <String, dynamic>{};
      if (_dateFrom != null) {
        qp['date_from'] = _dateFrom!.toIso8601String().split('T').first;
      }
      if (_dateTo != null) {
        qp['date_to'] = _dateTo!.toIso8601String().split('T').first;
      }
      final client = ref.read(apiClientProvider);
      final results = await Future.wait([
        client.request('/dashboard/overview/', queryParameters: qp),
        client
            .request('/reports/monthly-revenue/', queryParameters: qp)
            .catchError((_) => {'rows': []}),
      ]);
      if (!mounted) return;
      setState(() {
        _overview = Map<String, dynamic>.from(results[0] as Map);
        final rev = results[1] as Map;
        _monthlyRevenue = (rev['rows'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } catch (_) {
      if (mounted) setState(() => _error = 'Failed to load dashboard.');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _pickDateRange() async {
    final picked = await showDateRangePicker(
      context: context,
      firstDate: DateTime(2020),
      lastDate: DateTime(2035),
      initialDateRange: (_dateFrom != null && _dateTo != null)
          ? DateTimeRange(start: _dateFrom!, end: _dateTo!)
          : null,
    );
    if (picked != null) {
      setState(() {
        _dateFrom = picked.start;
        _dateTo = picked.end;
      });
      await _load();
    }
  }

  @override
  Widget build(BuildContext context) {
    final data = _overview;

    return RefreshIndicator(
      onRefresh: _load,
      color: AppColors.primary,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Agency Overview',
                      style: Theme.of(context).textTheme.headlineMedium,
                    ),
                    const SizedBox(height: 2),
                    Text(
                      'Real-time operational, pipeline, and financial metrics',
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
              OutlinedButton.icon(
                onPressed: _pickDateRange,
                icon: const Icon(Icons.date_range_outlined, size: 17),
                label: Text(
                  (_dateFrom != null && _dateTo != null) ? 'Filtered' : 'Dates',
                ),
              ),
            ],
          ),
          if (_dateFrom != null) ...[
            const SizedBox(height: 8),
            Align(
              alignment: Alignment.centerLeft,
              child: ActionChip(
                label: Text(
                  '${formatDateShort(_dateFrom!.toIso8601String())} – ${formatDateShort(_dateTo!.toIso8601String())}',
                  style: const TextStyle(fontSize: 11.5),
                ),
                onPressed: () {
                  setState(() {
                    _dateFrom = null;
                    _dateTo = null;
                  });
                  _load();
                },
              ),
            ),
          ],
          const SizedBox(height: 16),
          if (_error != null) ...[
            StatusBanner(message: _error!),
            const SizedBox(height: 12),
          ],
          if (_loading || data == null)
            const LoadingListPlaceholder(count: 4)
          else ...[
            GridView.count(
              crossAxisCount: 2,
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              childAspectRatio: 1.05,
              children: [
                KpiCard(
                  title: 'Invoiced Revenue',
                  value: formatCurrencyInr(data['invoiced_revenue']),
                  subtitle: 'Expenses: ${formatCurrencyInr(data['total_expenses'])}',
                  icon: Icons.receipt_long_outlined,
                  onTap: () => context.go('/finance'),
                ),
                KpiCard(
                  title: 'Received Payments',
                  value: formatCurrencyInr(data['received_payments']),
                  subtitle: '${data['overdue_invoices'] ?? 0} overdue',
                  icon: Icons.account_balance_wallet_outlined,
                  iconBg: AppColors.successContainer,
                  iconColor: AppColors.success,
                  onTap: () => context.go('/finance'),
                ),
                KpiCard(
                  title: 'Leads / Clients',
                  value: '${data['total_leads'] ?? 0} / ${data['active_customers'] ?? 0}',
                  subtitle: 'New: ${data['new_leads'] ?? 0} • Follow-ups: ${data['upcoming_follow_ups'] ?? 0}',
                  icon: Icons.people_outline,
                  iconBg: AppColors.warningContainer,
                  iconColor: AppColors.secondary,
                  onTap: () => context.go('/leads'),
                ),
                KpiCard(
                  title: 'Projects / Tasks',
                  value: '${data['active_projects'] ?? 0} / ${data['pending_tasks'] ?? 0}',
                  subtitle: 'Overdue: ${data['overdue_tasks'] ?? 0} tasks',
                  icon: Icons.folder_outlined,
                  onTap: () => context.go('/projects'),
                ),
              ],
            ),
            const SizedBox(height: 16),
            _buildLeadPipelineChart(data),
            const SizedBox(height: 16),
            _buildProjectStatusChart(data),
            const SizedBox(height: 16),
            _buildMonthlyRevenueChart(),
            const SizedBox(height: 16),
            _buildRecentActivities(data),
          ],
        ],
      ),
    );
  }

  Widget _buildLeadPipelineChart(Map<String, dynamic> data) {
    final summary = (data['lead_pipeline_summary'] as List? ?? [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text('Lead Pipeline by Stage', style: Theme.of(context).textTheme.titleMedium),
              ),
              TextButton(
                onPressed: () => context.go('/leads'),
                child: const Text('Leads →'),
              ),
            ],
          ),
          const SizedBox(height: 12),
          if (summary.isEmpty)
            const Text('No leads recorded yet.', style: TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant))
          else
            RepaintBoundary(
              child: SizedBox(
                height: 200,
                child: BarChart(
                  duration: Duration.zero,
                  BarChartData(
                  gridData: FlGridData(
                    show: true,
                    drawVerticalLine: false,
                    getDrawingHorizontalLine: (_) =>
                        const FlLine(color: AppColors.outlineVariant, strokeWidth: 1),
                  ),
                  borderData: FlBorderData(show: false),
                  titlesData: FlTitlesData(
                    topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 28,
                        getTitlesWidget: (v, _) => Text(
                          v.toInt().toString(),
                          style: const TextStyle(fontSize: 10, color: AppColors.onSurfaceVariant),
                        ),
                      ),
                    ),
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 34,
                        getTitlesWidget: (v, _) {
                          final idx = v.toInt();
                          if (idx < 0 || idx >= summary.length) return const SizedBox();
                          final lbl = formatLabel(summary[idx]['status']?.toString());
                          return Padding(
                            padding: const EdgeInsets.only(top: 6),
                            child: Text(
                              lbl.split(' ').first,
                              style: const TextStyle(fontSize: 10, color: AppColors.onSurfaceVariant),
                            ),
                          );
                        },
                      ),
                    ),
                  ),
                  barGroups: List.generate(summary.length, (i) {
                    final status = summary[i]['status']?.toString() ?? '';
                    final count = (summary[i]['count'] as num?)?.toDouble() ?? 0;
                    final highlight = status == 'WON' || status == 'NEGOTIATION';
                    return BarChartGroupData(
                      x: i,
                      barRods: [
                        BarChartRodData(
                          toY: count,
                          width: 20,
                          color: highlight ? AppColors.accent : AppColors.primary,
                          borderRadius: const BorderRadius.vertical(top: Radius.circular(4)),
                        ),
                      ],
                    );
                  }),
                ),
              ),
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildProjectStatusChart(Map<String, dynamic> data) {
    final summary = (data['project_status_summary'] as List? ?? [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text('Project Status', style: Theme.of(context).textTheme.titleMedium),
              ),
              TextButton(
                onPressed: () => context.go('/projects'),
                child: const Text('Projects →'),
              ),
            ],
          ),
          const SizedBox(height: 12),
          if (summary.isEmpty)
            const Text('No projects recorded yet.', style: TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant))
          else
            Row(
              children: [
                RepaintBoundary(
                  child: SizedBox(
                    height: 150,
                    width: 150,
                    child: PieChart(
                      duration: Duration.zero,
                      PieChartData(
                      centerSpaceRadius: 34,
                      sectionsSpace: 2,
                      sections: List.generate(summary.length, (i) {
                        final cnt = (summary[i]['count'] as num?)?.toDouble() ?? 0;
                        return PieChartSectionData(
                          value: cnt,
                          color: _chartPalette[i % _chartPalette.length],
                          radius: 30,
                          title: '${cnt.toInt()}',
                          titleStyle: const TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w700,
                            color: Colors.white,
                          ),
                        );
                      }),
                    ),
                  ),
                ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: List.generate(summary.length, (i) {
                      final color = _chartPalette[i % _chartPalette.length];
                      return Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Row(
                          children: [
                            Container(
                              width: 10,
                              height: 10,
                              decoration: BoxDecoration(
                                color: color,
                                borderRadius: BorderRadius.circular(3),
                              ),
                            ),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                formatLabel(summary[i]['status']?.toString()),
                                style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w500),
                              ),
                            ),
                            Text(
                              '${summary[i]['count']}',
                              style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 12.5),
                            ),
                          ],
                        ),
                      );
                    }),
                  ),
                ),
              ],
            ),
        ],
      ),
    );
  }

  Widget _buildMonthlyRevenueChart() {
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text('Monthly Revenue vs Collections', style: Theme.of(context).textTheme.titleMedium),
              ),
              TextButton(
                onPressed: () => context.go('/reports'),
                child: const Text('Reports →'),
              ),
            ],
          ),
          const SizedBox(height: 12),
          if (_monthlyRevenue.isEmpty)
            const Text('No monthly invoice data recorded yet.', style: TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant))
          else
            RepaintBoundary(
              child: SizedBox(
                height: 190,
                child: LineChart(
                  duration: Duration.zero,
                  LineChartData(
                  gridData: FlGridData(
                    show: true,
                    drawVerticalLine: false,
                    getDrawingHorizontalLine: (_) =>
                        const FlLine(color: AppColors.outlineVariant, strokeWidth: 1),
                  ),
                  borderData: FlBorderData(show: false),
                  titlesData: FlTitlesData(
                    topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                    leftTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        reservedSize: 44,
                        getTitlesWidget: (v, _) => Text(
                          v >= 1000 ? '${(v / 1000).toStringAsFixed(0)}k' : v.toInt().toString(),
                          style: const TextStyle(fontSize: 10, color: AppColors.onSurfaceVariant),
                        ),
                      ),
                    ),
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        interval: 1,
                        reservedSize: 28,
                        getTitlesWidget: (v, _) {
                          if (v != v.roundToDouble()) return const SizedBox();
                          final idx = v.toInt();
                          if (idx < 0 || idx >= _monthlyRevenue.length) return const SizedBox();
                          return Padding(
                            padding: const EdgeInsets.only(top: 6),
                            child: Text(
                              _monthlyRevenue[idx]['month']?.toString() ?? '',
                              style: const TextStyle(fontSize: 10, color: AppColors.onSurfaceVariant),
                            ),
                          );
                        },
                      ),
                    ),
                  ),
                  lineBarsData: [
                    LineChartBarData(
                      isCurved: true,
                      color: AppColors.primary,
                      barWidth: 2.5,
                      spots: List.generate(_monthlyRevenue.length, (i) {
                        final y = double.tryParse(_monthlyRevenue[i]['invoiced']?.toString() ?? '0') ?? 0;
                        return FlSpot(i.toDouble(), y);
                      }),
                    ),
                    LineChartBarData(
                      isCurved: true,
                      color: AppColors.success,
                      barWidth: 2.5,
                      spots: List.generate(_monthlyRevenue.length, (i) {
                        final y = double.tryParse(_monthlyRevenue[i]['collected']?.toString() ?? '0') ?? 0;
                        return FlSpot(i.toDouble(), y);
                      }),
                    ),
                  ],
                ),
              ),
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildRecentActivities(Map<String, dynamic> data) {
    final activities = (data['recent_activities'] as List? ?? [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text('Recent Activities', style: Theme.of(context).textTheme.titleMedium),
              ),
              TextButton(
                onPressed: () => context.go('/communication'),
                child: const Text('Full Log →'),
              ),
            ],
          ),
          const SizedBox(height: 8),
          if (activities.isEmpty)
            const Text('No recent activities logged.', style: TextStyle(fontSize: 12.5, color: AppColors.onSurfaceVariant))
          else
            ...activities.map((a) => Padding(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  child: Row(
                    children: [
                      AppBadge(label: a['activity_type']?.toString() ?? ''),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          a['subject']?.toString() ?? '',
                          style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500),
                        ),
                      ),
                      Text(
                        formatDateShort(a['activity_at']?.toString()),
                        style: const TextStyle(fontSize: 11.5, color: AppColors.muted),
                      ),
                    ],
                  ),
                )),
        ],
      ),
    );
  }
}
