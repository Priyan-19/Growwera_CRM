import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/network/api_client.dart';
import '../../core/notifications/push_notification_service.dart';
import '../../core/theme/app_theme.dart';
import '../../core/update/app_update_service.dart';
import '../../core/utils/formatters.dart';
import '../../features/auth/presentation/auth_controller.dart';

class _NavItem {
  const _NavItem({
    required this.route,
    required this.label,
    required this.icon,
    required this.perm,
    this.roles,
  });

  final String route;
  final String label;
  final IconData icon;
  final String perm;
  final List<String>? roles;
}

class _NavSection {
  const _NavSection({required this.title, required this.items});

  final String title;
  final List<_NavItem> items;
}

const _sections = [
  _NavSection(
    title: 'Overview',
    items: [
      _NavItem(
        route: '/',
        label: 'Dashboard',
        icon: Icons.dashboard_outlined,
        perm: 'dashboard.view',
      ),
    ],
  ),
  _NavSection(
    title: 'CRM & Revenue',
    items: [
      _NavItem(route: '/leads', label: 'Leads', icon: Icons.people_outline, perm: 'leads.view'),
      _NavItem(route: '/customers', label: 'Customers', icon: Icons.business_outlined, perm: 'customers.view'),
      _NavItem(route: '/sales', label: 'Sales', icon: Icons.work_outline, perm: 'sales.view'),
      _NavItem(route: '/services', label: 'Services', icon: Icons.layers_outlined, perm: 'services.view'),
    ],
  ),
  _NavSection(
    title: 'Delivery & Team',
    items: [
      _NavItem(route: '/projects', label: 'Projects', icon: Icons.folder_outlined, perm: 'projects.view'),
      _NavItem(route: '/tasks', label: 'Tasks', icon: Icons.check_box_outlined, perm: 'tasks.view'),
      _NavItem(route: '/employees', label: 'Employees', icon: Icons.badge_outlined, perm: 'employees.view'),
    ],
  ),
  _NavSection(
    title: 'Operations',
    items: [
      _NavItem(route: '/finance', label: 'Finance', icon: Icons.receipt_long_outlined, perm: 'finance.view'),
      _NavItem(route: '/communication', label: 'Communication', icon: Icons.chat_bubble_outline, perm: 'communication.view'),
      _NavItem(route: '/reports', label: 'Reports', icon: Icons.bar_chart_outlined, perm: 'reports.view'),
      _NavItem(
        route: '/users',
        label: 'Users',
        icon: Icons.manage_accounts_outlined,
        perm: 'users.view',
        roles: ['OWNER', 'ADMIN'],
      ),
      _NavItem(route: '/settings', label: 'Settings', icon: Icons.settings_outlined, perm: 'company.manage'),
    ],
  ),
];

class AppShell extends ConsumerStatefulWidget {
  const AppShell({super.key, required this.child});

  final Widget child;

  @override
  ConsumerState<AppShell> createState() => _AppShellState();
}

class _AppShellState extends ConsumerState<AppShell> with WidgetsBindingObserver {
  List<Map<String, dynamic>> _notifications = [];
  Timer? _pollTimer;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _initPushAndLoad();
  }

  Future<void> _initPushAndLoad() async {
    await ref.read(pushNotificationServiceProvider).initialize(
      onTapRoute: (route) {
        if (mounted) context.go(route);
      },
    );
    await _loadNotifications();
    _startPolling();
    if (mounted) {
      ref.read(appUpdateServiceProvider).checkForUpdate(context);
    }
  }

  void _startPolling() {
    _pollTimer?.cancel();
    _pollTimer = Timer.periodic(const Duration(seconds: 20), (_) {
      if (mounted) _loadNotifications();
    });
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      _loadNotifications();
      _startPolling();
    } else if (state == AppLifecycleState.paused ||
        state == AppLifecycleState.inactive) {
      _pollTimer?.cancel();
    }
  }

  @override
  void dispose() {
    _pollTimer?.cancel();
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  Future<void> _loadNotifications() async {
    try {
      final res = await ref.read(apiClientProvider).request('/notifications/');
      if (mounted && res is Map && res['results'] is List) {
        final list = (res['results'] as List)
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        setState(() {
          _notifications = list;
        });
        final unread = list.where((n) => n['is_read'] != true).toList();
        await ref.read(pushNotificationServiceProvider).syncAndDispatch(unread);
      }
    } catch (_) {}
  }

  Future<void> _markRead(String id) async {
    try {
      await ref.read(apiClientProvider).request('/notifications/$id/read/', method: 'POST');
      await _loadNotifications();
    } catch (_) {}
  }

  Future<void> _markAllRead() async {
    try {
      await ref.read(apiClientProvider).request('/notifications/read-all/', method: 'POST');
      await _loadNotifications();
    } catch (_) {}
  }

  void _openNotificationsSheet() {
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: AppColors.surfaceLowest,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
      ),
      builder: (ctx) {
        final unread = _notifications.where((n) => n['is_read'] != true).length;
        return SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text(
                      'Notifications',
                      style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                    ),
                    Row(
                      children: [
                        if (unread > 0)
                          TextButton(
                            onPressed: () {
                              Navigator.pop(ctx);
                              _markAllRead();
                            },
                            style: TextButton.styleFrom(
                              padding: const EdgeInsets.symmetric(horizontal: 8),
                              minimumSize: const Size(0, 28),
                            ),
                            child: const Text(
                              'Mark all read',
                              style: TextStyle(
                                fontSize: 12,
                                fontWeight: FontWeight.w600,
                                color: AppColors.secondary,
                              ),
                            ),
                          ),
                        const SizedBox(width: 4),
                        Text(
                          '$unread unread',
                          style: const TextStyle(
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                            color: AppColors.onSurfaceVariant,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                if (_notifications.isEmpty)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 20),
                    child: Center(
                      child: Text(
                        'No notifications yet.',
                        style: TextStyle(fontSize: 13, color: AppColors.onSurfaceVariant),
                      ),
                    ),
                  )
                else
                  Flexible(
                    child: ListView.separated(
                      shrinkWrap: true,
                      itemCount: _notifications.length.clamp(0, 10),
                      separatorBuilder: (_, __) => const SizedBox(height: 8),
                      itemBuilder: (_, idx) {
                        final n = _notifications[idx];
                        final isRead = n['is_read'] == true;
                        return InkWell(
                          onTap: () {
                            Navigator.pop(ctx);
                            if (!isRead) {
                              _markRead(n['id'].toString());
                            }
                            context.go(PushNotificationService.routeForNotification(n));
                          },
                          borderRadius: BorderRadius.circular(8),
                          child: Container(
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              color: isRead ? AppColors.surfaceLowest : AppColors.surface,
                              borderRadius: BorderRadius.circular(8),
                              border: Border.all(
                                color: isRead ? AppColors.outlineVariant : AppColors.accent,
                              ),
                            ),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  n['title']?.toString() ?? '',
                                  style: const TextStyle(
                                    fontWeight: FontWeight.w600,
                                    fontSize: 13,
                                  ),
                                ),
                                const SizedBox(height: 2),
                                Text(
                                  n['message']?.toString() ?? '',
                                  style: const TextStyle(
                                    fontSize: 12,
                                    color: AppColors.onSurfaceVariant,
                                  ),
                                ),
                                if (!isRead)
                                  TextButton(
                                    onPressed: () {
                                      Navigator.pop(ctx);
                                      _markRead(n['id'].toString());
                                    },
                                    style: TextButton.styleFrom(
                                      padding: EdgeInsets.zero,
                                      minimumSize: const Size(0, 28),
                                    ),
                                    child: const Text(
                                      'Mark as read',
                                      style: TextStyle(
                                        fontSize: 12,
                                        fontWeight: FontWeight.w600,
                                        color: AppColors.secondary,
                                      ),
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        );
                      },
                    ),
                  ),
              ],
            ),
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final auth = ref.watch(authProvider);
    final user = auth.user;
    final currentPath = GoRouterState.of(context).matchedLocation;
    final unreadCount = _notifications.where((n) => n['is_read'] != true).length;

    final primaryRoutes = ['/', '/leads', '/customers', '/projects', '/tasks'];
    final navIndex = primaryRoutes.indexOf(currentPath);

    return Scaffold(
      appBar: AppBar(
        titleSpacing: 0,
        title: Row(
          children: [
            Image.asset('assets/logos/growera_logo.png', height: 26, fit: BoxFit.contain),
            const SizedBox(width: 8),
            Container(
              height: 16,
              width: 1,
              color: AppColors.outlineVariant,
            ),
            const SizedBox(width: 8),
            const Text(
              'CRM',
              style: TextStyle(
                fontSize: 15,
                fontWeight: FontWeight.w700,
                color: AppColors.primary,
              ),
            ),
          ],
        ),
        bottom: const PreferredSize(
          preferredSize: Size.fromHeight(1),
          child: Divider(height: 1, color: AppColors.outlineVariant),
        ),
        actions: [
          Stack(
            alignment: Alignment.center,
            children: [
              IconButton(
                tooltip: 'Notifications',
                onPressed: _openNotificationsSheet,
                icon: const Icon(Icons.notifications_outlined, size: 22),
              ),
              if (unreadCount > 0)
                Positioned(
                  right: 8,
                  top: 8,
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 1),
                    decoration: BoxDecoration(
                      color: AppColors.accent,
                      borderRadius: BorderRadius.circular(999),
                    ),
                    child: Text(
                      '$unreadCount',
                      style: const TextStyle(
                        fontSize: 10,
                        fontWeight: FontWeight.w700,
                        color: AppColors.primary,
                      ),
                    ),
                  ),
                ),
            ],
          ),
          Padding(
            padding: const EdgeInsets.only(right: 6),
            child: CircleAvatar(
              radius: 15,
              backgroundColor: AppColors.accent,
              child: Text(
                user?.initials ?? 'U',
                style: const TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.w700,
                  color: AppColors.primary,
                ),
              ),
            ),
          ),
          IconButton(
            tooltip: 'Sign out',
            onPressed: () async {
              await ref.read(authProvider.notifier).logout();
              if (context.mounted) context.go('/login');
            },
            icon: const Icon(Icons.logout, size: 20, color: AppColors.onSurfaceVariant),
          ),
        ],
      ),
      drawer: Drawer(
        backgroundColor: AppColors.surfaceLowest,
        child: SafeArea(
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 14, 16, 12),
                child: Row(
                  children: [
                    CircleAvatar(
                      radius: 18,
                      backgroundColor: AppColors.accent,
                      child: Text(
                        user?.initials ?? 'U',
                        style: const TextStyle(
                          fontWeight: FontWeight.w700,
                          color: AppColors.primary,
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            user?.fullName ?? '',
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                          ),
                          Text(
                            formatLabel(user?.role),
                            style: const TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w600,
                              color: AppColors.muted,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const Divider(),
              Expanded(
                child: ListView(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                  children: _sections.map((sec) {
                    final visibleItems = sec.items.where((item) {
                      if (item.roles != null && user != null && item.roles!.contains(user.role)) {
                        return true;
                      }
                      return auth.hasPermission(item.perm);
                    }).toList();
                    if (visibleItems.isEmpty) return const SizedBox.shrink();
                    return Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Padding(
                          padding: const EdgeInsets.fromLTRB(10, 10, 10, 6),
                          child: Text(
                            sec.title.toUpperCase(),
                            style: const TextStyle(
                              fontSize: 10.5,
                              fontWeight: FontWeight.w700,
                              letterSpacing: 0.9,
                              color: AppColors.muted,
                            ),
                          ),
                        ),
                        ...visibleItems.map((item) {
                          final active = currentPath == item.route;
                          return Padding(
                            padding: const EdgeInsets.only(bottom: 3),
                            child: ListTile(
                              dense: true,
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(8),
                              ),
                              tileColor: active ? AppColors.primary : null,
                              leading: Icon(
                                item.icon,
                                size: 20,
                                color: active ? AppColors.accent : AppColors.muted,
                              ),
                              title: Text(
                                item.label,
                                style: TextStyle(
                                  fontSize: 13.5,
                                  fontWeight: active ? FontWeight.w600 : FontWeight.w500,
                                  color: active ? AppColors.onPrimary : AppColors.onSurfaceVariant,
                                ),
                              ),
                              onTap: () {
                                Navigator.pop(context);
                                context.go(item.route);
                              },
                            ),
                          );
                        }),
                      ],
                    );
                  }).toList(),
                ),
              ),
              const Divider(),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Row(
                      children: [
                        Icon(
                          Icons.verified_user_outlined,
                          size: 16,
                          color: (user?.totpEnabled ?? false)
                              ? AppColors.success
                              : AppColors.muted,
                        ),
                        const SizedBox(width: 6),
                        Text(
                          (user?.totpEnabled ?? false) ? '2FA Protected' : 'Workspace',
                          style: const TextStyle(fontSize: 12, color: AppColors.muted),
                        ),
                      ],
                    ),
                    Text(
                      formatLabel(user?.role),
                      style: const TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w700,
                        color: AppColors.onSurfaceVariant,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
      body: widget.child,
      bottomNavigationBar: NavigationBar(
        backgroundColor: AppColors.surfaceLowest,
        indicatorColor: AppColors.primary,
        selectedIndex: navIndex >= 0 ? navIndex : 0,
        onDestinationSelected: (idx) => context.go(primaryRoutes[idx]),
        destinations: [
          NavigationDestination(
            icon: const Icon(Icons.dashboard_outlined),
            selectedIcon: const Icon(Icons.dashboard, color: AppColors.accent),
            label: 'Home',
          ),
          NavigationDestination(
            icon: const Icon(Icons.people_outline),
            selectedIcon: const Icon(Icons.people, color: AppColors.accent),
            label: 'Leads',
          ),
          NavigationDestination(
            icon: const Icon(Icons.business_outlined),
            selectedIcon: const Icon(Icons.business, color: AppColors.accent),
            label: 'Clients',
          ),
          NavigationDestination(
            icon: const Icon(Icons.folder_outlined),
            selectedIcon: const Icon(Icons.folder, color: AppColors.accent),
            label: 'Projects',
          ),
          NavigationDestination(
            icon: const Icon(Icons.check_box_outlined),
            selectedIcon: const Icon(Icons.check_box, color: AppColors.accent),
            label: 'Tasks',
          ),
        ],
      ),
    );
  }
}
