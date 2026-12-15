import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Plus, Search, ShieldCheck, Trash2, UserPlus, X } from "lucide-react";
import { apiRequest } from "@/api/client";
import { useAuth } from "@/hooks/useAuth";
import type { User, UserRole } from "@/types/auth";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { TableCardSkeleton } from "@/components/ui/skeleton";

interface PaginatedUsers {
  results: User[];
  count: number;
}

const ROLE_OPTIONS_OWNER: UserRole[] = ["EMPLOYEE", "ADMIN", "CLIENT"];

export function UsersPage() {
  const { user: currentUser } = useAuth();
  const isOwner = currentUser?.role === "OWNER";
  const canCreate = currentUser?.role === "OWNER" || currentUser?.role === "ADMIN";

  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState<string>("");
  const [showForm, setShowForm] = useState(false);

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>("EMPLOYEE");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadUsers = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (search.trim()) params.set("search", search.trim());
      if (roleFilter) params.set("role", roleFilter);
      const qs = params.toString() ? `?${params.toString()}` : "";
      const res = await apiRequest<PaginatedUsers>(`/users/${qs}`);
      setUsers(res.results ?? []);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load users.");
    } finally {
      setLoading(false);
    }
  }, [search, roleFilter]);

  useEffect(() => {
    void loadUsers();
  }, [loadUsers]);

  async function handleCreateUser(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSubmitting(true);
    try {
      const created = await apiRequest<User>("/users/", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName.trim(),
          email: email.trim(),
          password,
          role: isOwner ? role : "EMPLOYEE",
        }),
      });
      setSuccess(`User "${created.full_name}" (${created.role}) created.`);
      setFullName("");
      setEmail("");
      setPassword("");
      setRole("EMPLOYEE");
      setShowForm(false);
      await loadUsers();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create user.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleToggleActive(target: User) {
    setError(null);
    setSuccess(null);
    try {
      const updated = await apiRequest<User>(`/users/${target.id}/`, {
        method: "PATCH",
        body: JSON.stringify({ is_active: !target.is_active }),
      });
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
      setSuccess(
        `${updated.full_name} is now ${updated.is_active ? "active" : "inactive"}.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update user status.");
    }
  }

  async function handleDeleteUser(target: User) {
    if (!window.confirm(`Delete user "${target.full_name}" (${target.email}) permanently?`)) {
      return;
    }
    setError(null);
    setSuccess(null);
    try {
      await apiRequest<void>(`/users/${target.id}/`, {
        method: "DELETE",
      });
      setUsers((prev) => prev.filter((u) => u.id !== target.id));
      setSuccess(`User "${target.full_name}" has been deleted.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete user.");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Operations / Users"
        title="Users & Access"
        subtitle="Create and manage user accounts for employees, admins, and clients"
        actions={
          canCreate && (
            <Button
              variant="accent"
              onClick={() => {
                setShowForm((v) => !v);
                setError(null);
              }}
            >
              {showForm ? (
                <>
                  <X className="w-4 h-4 mr-1.5" aria-hidden="true" />
                  Close
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4 mr-1.5" aria-hidden="true" />
                  Add User
                </>
              )}
            </Button>
          )
        }
      />

      {error && (
        <div
          role="alert"
          className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]"
        >
          {error}
        </div>
      )}
      {success && (
        <div className="border border-[#BBF7D0] bg-[#DCFCE7] text-[#166534] text-xs px-3 py-2 rounded-[4px]">
          {success}
        </div>
      )}

      {showForm && canCreate && (
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <UserPlus className="w-4 h-4 text-[#0F172A]" aria-hidden="true" />
              <h2 className="text-[15px] font-semibold text-[#0F172A]">Add New User</h2>
            </div>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreateUser} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
              <div>
                <label htmlFor="new-user-name" className="block font-semibold text-[#0F172A] mb-1">
                  Full Name
                </label>
                <Input
                  id="new-user-name"
                  required
                  placeholder="Riya Verma"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="new-user-email" className="block font-semibold text-[#0F172A] mb-1">
                  Work Email
                </label>
                <Input
                  id="new-user-email"
                  type="email"
                  required
                  placeholder="riya@growwera.in"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="new-user-password" className="block font-semibold text-[#0F172A] mb-1">
                  Temporary Password
                </label>
                <Input
                  id="new-user-password"
                  type="password"
                  required
                  minLength={10}
                  placeholder="Min 10 characters"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="new-user-role" className="block font-semibold text-[#0F172A] mb-1">
                  Role
                </label>
                <select
                  id="new-user-role"
                  value={isOwner ? role : "EMPLOYEE"}
                  disabled={!isOwner}
                  onChange={(e) => setRole(e.target.value as UserRole)}
                  className="w-full h-10 px-3.5 rounded-[6px] border border-[#E2E8F0] bg-[#FFFFFF] text-[13px] text-[#0F172A] disabled:bg-[#F1F5F9]"
                >
                  {(isOwner ? ROLE_OPTIONS_OWNER : (["EMPLOYEE"] as UserRole[])).map((r) => (
                    <option key={r} value={r}>
                      {r}
                    </option>
                  ))}
                </select>
              </div>
              <div className="md:col-span-2 lg:col-span-4 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setShowForm(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="accent" disabled={submitting}>
                  {submitting ? "Creating..." : "Create User"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[220px]">
            <Search className="w-4 h-4 text-[#475569] absolute left-3.5 top-3 pointer-events-none" aria-hidden="true" />
            <Input
              aria-label="Search users"
              placeholder="Search by name or email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-10"
            />
          </div>
          <select
            aria-label="Filter by role"
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
            className="w-full sm:w-auto h-10 px-3.5 rounded-[6px] border border-[#E2E8F0] bg-[#FFFFFF] text-base sm:text-[13px] text-[#0F172A]"
          >
            <option value="">All Roles</option>
            <option value="OWNER">OWNER</option>
            <option value="ADMIN">ADMIN</option>
            <option value="EMPLOYEE">EMPLOYEE</option>
            <option value="CLIENT">CLIENT</option>
          </select>
        </CardContent>
      </Card>

      {loading ? (
        <TableCardSkeleton rows={5} cols={5} />
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            {users.length === 0 ? (
              <div className="p-6 text-xs text-[#475569]">No users found.</div>
            ) : (
              <table className="w-full min-w-[660px] text-left border-collapse">
                <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                  <tr>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Name</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Email</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Role</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">2FA (TOTP)</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Status</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                  {users.map((u) => {
                    const canToggle =
                      u.id !== currentUser?.id &&
                      (isOwner || (currentUser?.role === "ADMIN" && u.role === "EMPLOYEE"));
                    return (
                      <tr key={u.id} className="hover:bg-[#F8FAFC]">
                        <td className="px-5 py-3.5 font-semibold text-[#0F172A]">{u.full_name}</td>
                        <td className="px-5 py-3.5 text-[#475569] font-mono-num">{u.email}</td>
                        <td className="px-5 py-3.5">
                          <Badge tone={u.role === "OWNER" || u.role === "ADMIN" ? "accent" : "neutral"}>
                            {u.role}
                          </Badge>
                        </td>
                        <td className="px-5 py-3.5">
                          <span className="inline-flex items-center gap-1.5 text-xs text-[#475569]">
                            <ShieldCheck
                              className={`w-4 h-4 ${u.totp_enabled ? "text-[#15803D]" : "text-[#94A3B8]"}`}
                              aria-hidden="true"
                            />
                            {u.totp_enabled ? "Enabled" : "Not Enabled"}
                          </span>
                        </td>
                        <td className="px-5 py-3.5">
                          <Badge tone={u.is_active ? "success" : "destructive"}>
                            {u.is_active ? "Active" : "Inactive"}
                          </Badge>
                        </td>
                        <td className="px-5 py-3.5 text-right">
                          {canToggle ? (
                            <div className="inline-flex items-center justify-end gap-2">
                              <Button
                                type="button"
                                variant="outline"
                                size="sm"
                                onClick={() => void handleToggleActive(u)}
                              >
                                {u.is_active ? "Deactivate" : "Activate"}
                              </Button>
                              {!u.is_active && (
                                <Button
                                  type="button"
                                  variant="outline"
                                  size="sm"
                                  className="border-[#FECACA] text-[#B91C1C] hover:bg-[#FEE2E2]"
                                  onClick={() => void handleDeleteUser(u)}
                                >
                                  <Trash2 className="w-3.5 h-3.5 mr-1" aria-hidden="true" />
                                  Delete
                                </Button>
                              )}
                            </div>
                          ) : (
                            <span className="text-xs text-[#94A3B8]">—</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </div>
        </Card>
      )}
    </div>
  );
}
