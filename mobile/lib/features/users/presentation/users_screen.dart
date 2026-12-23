import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/app_widgets.dart';
import '../../auth/data/auth_models.dart';
import '../../auth/presentation/auth_controller.dart';

class UsersScreen extends ConsumerStatefulWidget {
  const UsersScreen({super.key});

  @override
  ConsumerState<UsersScreen> createState() => _UsersScreenState();
}

class _UsersScreenState extends ConsumerState<UsersScreen> {
  List<UserModel> _users = [];
  String _search = '';
  String _roleFilter = '';
  bool _loading = true;
  String? _error;
  String? _success;

  @override
  void initState() {
    super.initState();
    _loadUsers();
  }

  Future<void> _loadUsers() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final qp = <String, dynamic>{};
      if (_search.trim().isNotEmpty) qp['search'] = _search.trim();
      if (_roleFilter.isNotEmpty) qp['role'] = _roleFilter;
      final res = await ref.read(apiClientProvider).request('/users/', queryParameters: qp);
      if (!mounted) return;
      setState(() {
        _users = ((res as Map)['results'] as List? ?? [])
            .map((e) => UserModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _toggleActive(UserModel target) async {
    setState(() {
      _error = null;
      _success = null;
    });
    try {
      await ref.read(apiClientProvider).request(
        '/users/${target.id}/',
        method: 'PATCH',
        data: {'is_active': !target.isActive},
      );
      setState(() => _success =
          '${target.fullName} is now ${!target.isActive ? 'active' : 'inactive'}.');
      await _loadUsers();
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    }
  }

  Future<void> _deleteUser(UserModel target) async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Delete User'),
        content: Text('Delete "${target.fullName}" (${target.email}) permanently?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          ElevatedButton(
            style: ElevatedButton.styleFrom(backgroundColor: AppColors.error),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Delete'),
          ),
        ],
      ),
    );
    if (confirm != true) return;
    setState(() {
      _error = null;
      _success = null;
    });
    try {
      await ref.read(apiClientProvider).request('/users/${target.id}/', method: 'DELETE');
      setState(() => _success = 'User "${target.fullName}" deleted.');
      await _loadUsers();
    } on ApiException catch (e) {
      setState(() => _error = e.message);
    }
  }

  void _openCreateUserSheet(bool isOwner) {
    final nameCtrl = TextEditingController();
    final emailCtrl = TextEditingController();
    final passCtrl = TextEditingController();
    var role = 'EMPLOYEE';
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
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text('Add New User', style: Theme.of(ctx).textTheme.titleLarge),
                  const SizedBox(height: 14),
                  TextFormField(
                    controller: nameCtrl,
                    decoration: const InputDecoration(labelText: 'Full Name *'),
                    validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: emailCtrl,
                    keyboardType: TextInputType.emailAddress,
                    decoration: const InputDecoration(labelText: 'Work Email *'),
                    validator: (v) => (v == null || !v.contains('@')) ? 'Required' : null,
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: passCtrl,
                    obscureText: true,
                    decoration: const InputDecoration(labelText: 'Temporary Password (min 10 chars) *'),
                    validator: (v) => (v == null || v.length < 10) ? 'Min 10 characters' : null,
                  ),
                  const SizedBox(height: 12),
                  DropdownButtonFormField<String>(
                    initialValue: isOwner ? role : 'EMPLOYEE',
                    decoration: const InputDecoration(labelText: 'Role'),
                    items: (isOwner ? ['EMPLOYEE', 'ADMIN', 'CLIENT'] : ['EMPLOYEE'])
                        .map((r) => DropdownMenuItem(value: r, child: Text(formatLabel(r))))
                        .toList(),
                    onChanged: isOwner
                        ? (v) => setSheet(() => role = v ?? 'EMPLOYEE')
                        : null,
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
                          '/users/',
                          method: 'POST',
                          data: {
                            'full_name': nameCtrl.text.trim(),
                            'email': emailCtrl.text.trim(),
                            'password': passCtrl.text,
                            'role': isOwner ? role : 'EMPLOYEE',
                          },
                        );
                        if (ctx.mounted) Navigator.pop(ctx);
                        setState(() => _success = 'User "${nameCtrl.text.trim()}" created.');
                        await _loadUsers();
                      } on ApiException catch (e) {
                        if (mounted) setState(() => _error = e.message);
                      }
                    },
                    child: const Text('Create User'),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final currentUser = ref.watch(authProvider).user;
    final isOwner = currentUser?.role == 'OWNER';
    final canCreate = isOwner || currentUser?.role == 'ADMIN';

    return Scaffold(
      backgroundColor: AppColors.surface,
      floatingActionButton: canCreate
          ? FloatingActionButton.extended(
              backgroundColor: AppColors.accent,
              foregroundColor: AppColors.primary,
              onPressed: () => _openCreateUserSheet(isOwner),
              icon: const Icon(Icons.person_add_outlined),
              label: const Text('Add User'),
            )
          : null,
      body: RefreshIndicator(
        onRefresh: _loadUsers,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 88),
          children: [
            Text('Users & Access', style: Theme.of(context).textTheme.headlineMedium),
            const SizedBox(height: 4),
            Text(
              'Create and manage user accounts for employees, admins, and clients',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    decoration: const InputDecoration(
                      hintText: 'Search name or email...',
                      prefixIcon: Icon(Icons.search, size: 19),
                    ),
                    onChanged: (v) {
                      _search = v;
                      _loadUsers();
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
                      value: _roleFilter,
                      items: const [
                        DropdownMenuItem(value: '', child: Text('All')),
                        DropdownMenuItem(value: 'OWNER', child: Text('Owner')),
                        DropdownMenuItem(value: 'ADMIN', child: Text('Admin')),
                        DropdownMenuItem(value: 'EMPLOYEE', child: Text('Employee')),
                        DropdownMenuItem(value: 'CLIENT', child: Text('Client')),
                      ],
                      onChanged: (v) {
                        _roleFilter = v ?? '';
                        _loadUsers();
                      },
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),
            if (_error != null) ...[
              StatusBanner(message: _error!),
              const SizedBox(height: 10),
            ],
            if (_success != null) ...[
              StatusBanner(message: _success!, isError: false),
              const SizedBox(height: 10),
            ],
            if (_loading)
              const LoadingListPlaceholder()
            else if (_users.isEmpty)
              const EmptyState(message: 'No users found.')
            else
              ..._users.map((u) {
                final canManage = u.id != currentUser?.id &&
                    (isOwner || (currentUser?.role == 'ADMIN' && u.role == 'EMPLOYEE'));
                return Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: AppCard(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    u.fullName,
                                    style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
                                  ),
                                  Text(
                                    u.email,
                                    style: const TextStyle(
                                      fontSize: 12,
                                      color: AppColors.onSurfaceVariant,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            AppBadge(
                              label: u.role,
                              tone: (u.role == 'OWNER' || u.role == 'ADMIN')
                                  ? AppBadgeTone.accent
                                  : AppBadgeTone.neutral,
                            ),
                          ],
                        ),
                        const SizedBox(height: 10),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Row(
                              children: [
                                AppBadge(
                                  label: u.isActive ? 'Active' : 'Inactive',
                                  tone: u.isActive
                                      ? AppBadgeTone.success
                                      : AppBadgeTone.destructive,
                                ),
                                const SizedBox(width: 8),
                                Icon(
                                  Icons.verified_user_outlined,
                                  size: 15,
                                  color: u.totpEnabled ? AppColors.success : AppColors.muted,
                                ),
                                const SizedBox(width: 4),
                                Text(
                                  u.totpEnabled ? '2FA' : 'No 2FA',
                                  style: const TextStyle(fontSize: 11.5, color: AppColors.muted),
                                ),
                              ],
                            ),
                            if (canManage)
                              Row(
                                children: [
                                  OutlinedButton(
                                    onPressed: () => _toggleActive(u),
                                    child: Text(u.isActive ? 'Deactivate' : 'Activate'),
                                  ),
                                  if (!u.isActive) ...[
                                    const SizedBox(width: 8),
                                    OutlinedButton(
                                      style: OutlinedButton.styleFrom(
                                        foregroundColor: AppColors.error,
                                        side: const BorderSide(color: Color(0xFFFECACA)),
                                      ),
                                      onPressed: () => _deleteUser(u),
                                      child: const Text('Delete'),
                                    ),
                                  ],
                                ],
                              ),
                          ],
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
