import 'package:flutter_test/flutter_test.dart';
import 'package:growwera_crm/core/utils/formatters.dart';

void main() {
  group('formatters', () {
    test('formatLabel removes underscores and formats title case', () {
      expect(formatLabel('PROPOSAL_SENT'), 'Proposal Sent');
      expect(formatLabel('IN_PROGRESS'), 'In Progress');
      expect(formatLabel('FOLLOW_UP'), 'Follow Up');
      expect(formatLabel('OWNER'), 'Owner');
      expect(formatLabel(null), '—');
    });

    test('formatCurrencyInr formats INR values', () {
      expect(formatCurrencyInr('23600.00'), '₹23,600.00');
      expect(formatCurrencyInr(null), '₹0.00');
    });

    test('formatDateShort formats ISO dates', () {
      expect(formatDateShort('2026-12-15'), '15 Dec 2026');
      expect(formatDateShort(null), '—');
    });
  });
}
