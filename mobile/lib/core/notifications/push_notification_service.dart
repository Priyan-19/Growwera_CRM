import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

final pushNotificationServiceProvider = Provider<PushNotificationService>((ref) {
  return PushNotificationService();
});

class PushNotificationService {
  static const _channelId = 'growwera_crm_alerts';
  static const _channelName = 'Growwera CRM Alerts';
  static const _channelDescription =
      'Real-time alerts for leads, tasks, deals, invoices, tickets, and approvals';
  static const _seenIdsKey = 'growwera_seen_notif_ids';

  final FlutterLocalNotificationsPlugin _plugin = FlutterLocalNotificationsPlugin();
  bool _initialized = false;
  void Function(String route)? _onTapRoute;

  Future<void> initialize({required void Function(String route) onTapRoute}) async {
    _onTapRoute = onTapRoute;
    if (_initialized || kIsWeb) return;

    const androidInit = AndroidInitializationSettings('@mipmap/ic_launcher');
    const darwinInit = DarwinInitializationSettings(
      requestAlertPermission: true,
      requestBadgePermission: true,
      requestSoundPermission: true,
    );
    const initSettings = InitializationSettings(
      android: androidInit,
      iOS: darwinInit,
      macOS: darwinInit,
    );

    await _plugin.initialize(
      initSettings,
      onDidReceiveNotificationResponse: (response) {
        final route = response.payload;
        if (route != null && route.isNotEmpty) {
          _onTapRoute?.call(route);
        }
      },
    );

    final androidPlugin = _plugin
        .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    if (androidPlugin != null) {
      await androidPlugin.createNotificationChannel(
        const AndroidNotificationChannel(
          _channelId,
          _channelName,
          description: _channelDescription,
          importance: Importance.high,
        ),
      );
      await androidPlugin.requestNotificationsPermission();
    }

    _initialized = true;
  }

  static String routeForNotification(Map<String, dynamic> notif) {
    final entity = notif['related_entity_type']?.toString() ?? '';
    final type = notif['notification_type']?.toString() ?? '';
    switch (entity) {
      case 'Lead':
        return '/leads';
      case 'Task':
        return '/tasks';
      case 'Project':
        return '/projects';
      case 'Invoice':
      case 'Payment':
        return '/finance';
      case 'Deal':
      case 'Proposal':
      case 'Quotation':
        return '/sales';
      case 'CustomerService':
        return '/services';
      case 'Ticket':
        return '/communication';
      case 'LeaveRequest':
        return '/employees';
    }
    switch (type) {
      case 'FOLLOW_UP':
      case 'LEAD_ASSIGNED':
      case 'LEAD_CONVERTED':
        return '/leads';
      case 'TASK_ASSIGNED':
      case 'TASK_STATUS':
      case 'TASK_COMMENT':
        return '/tasks';
      case 'PROJECT_ASSIGNED':
      case 'PROJECT_MILESTONE':
        return '/projects';
      case 'INVOICE_DUE':
      case 'INVOICE_ISSUED':
      case 'PAYMENT_RECEIVED':
        return '/finance';
      case 'DEAL_STAGE':
      case 'PROPOSAL_STATUS':
        return '/sales';
      case 'RENEWAL':
        return '/services';
      case 'TICKET_CREATED':
      case 'TICKET_REPLY':
        return '/communication';
      case 'LEAVE_REQUEST':
      case 'LEAVE_STATUS':
        return '/employees';
      default:
        return '/';
    }
  }

  Future<void> syncAndDispatch(List<Map<String, dynamic>> unreadNotifications) async {
    if (kIsWeb || !_initialized || unreadNotifications.isEmpty) return;

    final prefs = await SharedPreferences.getInstance();
    final seen = (prefs.getStringList(_seenIdsKey) ?? <String>[]).toSet();
    final fresh = <Map<String, dynamic>>[];

    for (final item in unreadNotifications) {
      final id = item['id']?.toString();
      if (id == null || id.isEmpty) continue;
      if (!seen.contains(id)) {
        fresh.add(item);
      }
      seen.add(id);
    }

    if (fresh.isEmpty) return;

    final trimmedSeen = seen.toList();
    if (trimmedSeen.length > 200) {
      trimmedSeen.removeRange(0, trimmedSeen.length - 200);
    }
    await prefs.setStringList(_seenIdsKey, trimmedSeen);

    // Show up to 3 most recent notifications per sync batch to avoid flooding the tray.
    final toShow = fresh.take(3);
    for (final notif in toShow) {
      final id = notif['id'].toString();
      final title = notif['title']?.toString() ?? 'Growwera CRM';
      final body = notif['message']?.toString() ?? '';
      final route = routeForNotification(notif);

      await _plugin.show(
        id.hashCode & 0x7fffffff,
        title,
        body,
        const NotificationDetails(
          android: AndroidNotificationDetails(
            _channelId,
            _channelName,
            channelDescription: _channelDescription,
            importance: Importance.high,
            priority: Priority.high,
            icon: '@mipmap/ic_launcher',
          ),
          iOS: DarwinNotificationDetails(
            presentAlert: true,
            presentBadge: true,
            presentSound: true,
          ),
        ),
        payload: route,
      );
    }
  }
}
