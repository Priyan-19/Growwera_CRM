import 'package:intl/intl.dart';

String formatLabel(String? value) {
  if (value == null || value.isEmpty) return '—';
  if (!value.contains('_') && value != value.toUpperCase()) return value;
  return value
      .split('_')
      .where((w) => w.isNotEmpty)
      .map((w) => w[0].toUpperCase() + w.substring(1).toLowerCase())
      .join(' ');
}

String formatCurrencyInr(dynamic value) {
  if (value == null) return '₹0.00';
  final parsed = double.tryParse(value.toString()) ?? 0.0;
  final fmt = NumberFormat.currency(locale: 'en_IN', symbol: '₹', decimalDigits: 2);
  return fmt.format(parsed);
}

String formatDateShort(String? iso) {
  if (iso == null || iso.isEmpty) return '—';
  final parsed = DateTime.tryParse(iso);
  if (parsed == null) return iso;
  return DateFormat('dd MMM yyyy').format(parsed.toLocal());
}
