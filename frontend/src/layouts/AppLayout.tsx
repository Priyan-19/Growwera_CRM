import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import {
  LayoutDashboard,
  Users,
  Building2,
  Briefcase,
  Layers,
  FolderKanban,
  CheckSquare,
  UserCheck,
  Receipt,
  MessageSquare,
  BarChart3,
  Settings,
  UserCog,
  Bell,
  Search,
  LogOut,
  ShieldCheck,
  Menu,
  X,
} from "lucide-react";
import { cn } from "@/utils/cn";
import { useAuth } from "@/hooks/useAuth";
import { apiRequest } from "@/api/client";

const NAV_SECTIONS = [
  {
    title: "Overview",
    items: [{ to: "/", label: "Dashboard", icon: LayoutDashboard, perm: "dashboard.view" }],
  },
  {
    title: "CRM & Revenue",
    items: [
      { to: "/leads", label: "Leads", icon: Users, perm: "leads.view" },
      { to: "/customers", label: "Customers", icon: Building2, perm: "customers.view" },
      { to: "/sales", label: "Sales", icon: Briefcase, perm: "sales.view" },
      { to: "/services", label: "Services", icon: Layers, perm: "services.view" },
    ],
  },
  {
    title: "Delivery & Team",
    items: [
      { to: "/projects", label: "Projects", icon: FolderKanban, perm: "projects.view" },
      { to: "/tasks", label: "Tasks", icon: CheckSquare, perm: "tasks.view" },
      { to: "/employees", label: "Employees", icon: UserCheck, perm: "employees.view" },
    ],
  },
  {
    title: "Operations",
    items: [
      { to: "/finance", label: "Finance", icon: Receipt, perm: "finance.view" },
      { to: "/communication", label: "Communication", icon: MessageSquare, perm: "communication.view" },
      { to: "/reports", label: "Reports", icon: BarChart3, perm: "reports.view" },
      { to: "/users", label: "Users", icon: UserCog, perm: "users.view", roles: ["OWNER", "ADMIN"] },
      { to: "/settings", label: "Settings", icon: Settings, perm: "company.manage" },
    ],
  },
] as const;

interface NotificationItem {
  id: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export function AppLayout() {
  const { user, logout, hasPermission } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);

  useEffect(() => {
    apiRequest<{ results: NotificationItem[] }>("/notifications/")
      .then((res) => setNotifications(res.results ?? []))
      .catch(() => setNotifications([]));
  }, []);

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  async function markRead(id: string) {
    await apiRequest(`/notifications/${id}/read/`, { method: "POST" });
    setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  }

  const visibleSections = NAV_SECTIONS.map((sec) => ({
    ...sec,
    items: sec.items.filter((item) =>
      "roles" in item && item.roles
        ? Boolean(user && (item.roles as readonly string[]).includes(user.role)) ||
          hasPermission(item.perm)
        : hasPermission(item.perm),
    ),
  })).filter((sec) => sec.items.length > 0);
  const initials = (user?.full_name ?? "U")
    .split(" ")
    .map((p) => p[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="min-h-screen flex flex-col bg-[#F8FAFC] text-[#0F172A]">
      {/* Sticky Top Bar */}
      <header className="sticky top-0 z-30 h-14 sm:h-16 bg-[#FFFFFF]/95 backdrop-blur-md border-b border-[#E2E8F0] shadow-[0_1px_3px_rgba(15,23,42,0.04)] px-3 sm:px-4 lg:px-6 flex items-center justify-between gap-2 sm:gap-4">
        <div className="flex items-center gap-2.5 sm:gap-3 lg:w-60 shrink-0 min-w-0">
          <button
            type="button"
            aria-label="Toggle navigation"
            onClick={() => setMobileOpen((v) => !v)}
            className="lg:hidden inline-flex items-center justify-center w-9 h-9 rounded-[8px] border border-[#E2E8F0] text-[#0F172A] hover:bg-[#F1F5F9] active:scale-[0.97] transition-all cursor-pointer shrink-0"
          >
            {mobileOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
          </button>
          <div className="flex items-center gap-2.5 sm:gap-3.5 min-w-0">
            <img
              src="/growera_logo.png"
              alt="Growwera"
              className="h-8 sm:h-10 w-auto object-contain"
            />
            <span className="hidden sm:inline-flex items-center border-l border-[#E2E8F0] pl-3.5 py-0.5 font-headline font-bold text-lg leading-none tracking-wide text-[#0F172A]">
              CRM
            </span>
          </div>
        </div>

        <div className="hidden md:flex items-center flex-1 max-w-xl">
          <div className="relative w-full">
            <Search className="w-4 h-4 text-[#64748B] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" aria-hidden="true" />
            <input
              id="global-search"
              name="global-search"
              type="search"
              placeholder="Search leads, customers, deals, invoices..."
              aria-label="Global search"
              className="w-full h-10 pl-10 pr-12 rounded-[8px] border border-[#E2E8F0] bg-[#F8FAFC] text-[13px] text-[#0F172A] placeholder:text-[#64748B] hover:border-[#CBD5E1] hover:bg-[#F1F5F9]/60 focus:bg-[#FFFFFF] focus:outline-none focus:border-[#0F172A] focus:ring-2 focus:ring-[#0F172A]/10 transition-all"
            />
            <span className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 hidden lg:inline-flex items-center px-1.5 py-0.5 rounded-[4px] border border-[#E2E8F0] bg-[#FFFFFF] text-[10px] font-semibold text-[#64748B]">
              /
            </span>
          </div>
        </div>

        <div className="flex items-center gap-1.5 sm:gap-2.5 relative shrink-0">
          <button
            type="button"
            aria-label="Notifications"
            onClick={() => setNotifOpen((v) => !v)}
            className="relative inline-flex items-center justify-center w-9 h-9 rounded-[8px] border border-[#E2E8F0] bg-[#FFFFFF] text-[#0F172A] hover:bg-[#F1F5F9] hover:border-[#CBD5E1] active:scale-[0.97] transition-all cursor-pointer"
          >
            <Bell className="w-4 h-4" aria-hidden="true" />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 inline-flex items-center justify-center min-w-4 h-4 px-1 rounded-full bg-[#F7B500] text-[#0F172A] text-[10px] font-bold font-mono-num ring-2 ring-[#FFFFFF]">
                {unreadCount}
              </span>
            )}
          </button>

          <AnimatePresence>
            {notifOpen && (
              <motion.div
                initial={{ opacity: 0, y: -6, scale: 0.97 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -6, scale: 0.97 }}
                transition={{ duration: 0.16, ease: [0.16, 1, 0.3, 1] }}
                className="fixed sm:absolute left-3 right-3 sm:left-auto sm:right-0 top-16 sm:top-12 sm:w-84 bg-[#FFFFFF] border border-[#E2E8F0] rounded-[10px] shadow-lg p-3.5 z-40 origin-top-right"
              >
                <div className="flex items-center justify-between pb-2.5 mb-2.5 border-b border-[#E2E8F0]">
                  <span className="text-xs font-bold text-[#0F172A]">Notifications</span>
                  <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-mono-num">
                    {unreadCount} unread
                  </span>
                </div>
                {notifications.length === 0 ? (
                  <div className="text-xs text-[#475569] py-4 text-center">No notifications yet.</div>
                ) : (
                  <div className="space-y-2 max-h-64 overflow-auto">
                    {notifications.slice(0, 8).map((n) => (
                      <div
                        key={n.id}
                        className={cn(
                          "p-2.5 border border-[#E2E8F0] rounded-[8px] text-xs transition-colors",
                          !n.is_read ? "bg-[#F8FAFC] border-[#F7B500]" : "hover:bg-[#F8FAFC]",
                        )}
                      >
                        <div className="font-semibold text-[#0F172A]">{n.title}</div>
                        <div className="text-[#475569] mt-0.5">{n.message}</div>
                        {!n.is_read && (
                          <button
                            type="button"
                            onClick={() => void markRead(n.id)}
                            className="mt-1.5 text-[11px] font-semibold text-[#904D00] hover:underline cursor-pointer"
                          >
                            Mark as read
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>

          <div className="hidden sm:block h-6 w-px bg-[#E2E8F0] mx-0.5" />

          <div className="flex items-center gap-2 sm:gap-2.5 px-1.5 sm:px-2.5 py-1 sm:py-1.5 rounded-[8px] bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#CBD5E1] transition-colors">
            <div className="w-7 h-7 rounded-full bg-[#F7B500] text-[#0F172A] flex items-center justify-center text-xs font-bold shadow-xs">
              {initials}
            </div>
            <div className="hidden sm:flex flex-col leading-tight pr-1">
              <span className="text-xs font-semibold text-[#0F172A]">{user?.full_name}</span>
              <span className="text-[10px] font-semibold text-[#64748B] uppercase tracking-wider">{user?.role}</span>
            </div>
          </div>

          <button
            type="button"
            onClick={() => void logout()}
            aria-label="Sign out"
            title="Sign out"
            className="inline-flex items-center justify-center w-9 h-9 rounded-[8px] border border-[#E2E8F0] bg-[#FFFFFF] text-[#475569] hover:text-[#B91C1C] hover:border-[#B91C1C]/30 hover:bg-[#FEE2E2]/40 active:scale-[0.97] transition-all cursor-pointer"
          >
            <LogOut className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>
      </header>

      <div className="flex flex-1 min-h-0 relative">
        {/* Mobile Backdrop */}
        <AnimatePresence>
          {mobileOpen && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileOpen(false)}
              className="fixed inset-0 top-14 sm:top-16 bg-[#0F172A]/25 backdrop-blur-[1px] z-20 lg:hidden"
            />
          )}
        </AnimatePresence>

        {/* Persistent Sidebar */}
        <aside
          className={cn(
            "w-[272px] max-w-[85vw] lg:w-64 shrink-0 bg-[#FFFFFF] border-r border-[#E2E8F0] shadow-[1px_0_3px_rgba(15,23,42,0.03)] flex-col p-4 pb-8 overflow-y-auto overscroll-contain no-scrollbar",
            "lg:sticky lg:top-16 lg:h-[calc(100vh-4rem)]",
            mobileOpen ? "flex fixed top-14 bottom-0 sm:top-16 sm:bottom-0 left-0 z-30 shadow-xl" : "hidden lg:flex",
          )}
        >
          <nav aria-label="Main navigation" className="flex flex-col gap-4 flex-1">
            {visibleSections.map((section, sectionIdx) => (
              <div
                key={section.title}
                className={cn(
                  "flex flex-col gap-1",
                  sectionIdx > 0 && "pt-3 border-t border-[#F1F5F9]",
                )}
              >
                <div className="px-3 pb-1 text-[10px] font-bold uppercase tracking-[0.09em] text-[#64748B]">
                  {section.title}
                </div>
                {section.items.map(({ to, label, icon: Icon }) => (
                  <NavLink
                    key={to}
                    to={to}
                    end={to === "/"}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      cn(
                        "group relative flex items-center gap-3 px-3.5 py-2.5 rounded-[8px] text-[13.5px] font-medium transition-all duration-150",
                        isActive
                          ? "bg-[#0F172A] text-[#FFFFFF] shadow-sm"
                          : "text-[#475569] hover:bg-[#F1F5F9] hover:text-[#0F172A] hover:translate-x-0.5",
                      )
                    }
                  >
                    {({ isActive }) => (
                      <>
                        {isActive && (
                          <motion.span
                            layoutId="sidebar-active-indicator"
                            transition={{ type: "spring", stiffness: 380, damping: 30 }}
                            className="absolute left-0 top-2 bottom-2 w-[3px] rounded-r-full bg-[#F7B500]"
                          />
                        )}
                        <Icon
                          className={cn(
                            "w-[18px] h-[18px] shrink-0 transition-colors",
                            isActive
                              ? "text-[#F7B500]"
                              : "text-[#64748B] group-hover:text-[#0F172A]",
                          )}
                          aria-hidden="true"
                        />
                        <span>{label}</span>
                      </>
                    )}
                  </NavLink>
                ))}
              </div>
            ))}
          </nav>

          <div className="mt-6 pt-3.5 border-t border-[#F1F5F9] px-2 flex items-center justify-between text-[11px] text-[#64748B]">
            <span className="inline-flex items-center gap-1.5 font-medium">
              <ShieldCheck
                className={cn("w-3.5 h-3.5", user?.totp_enabled ? "text-[#15803D]" : "text-[#64748B]")}
                aria-hidden="true"
              />
              {user?.totp_enabled ? "2FA Protected" : "Workspace"}
            </span>
            <span className="font-mono-num text-[10px] font-semibold uppercase tracking-wider text-[#475569]">
              {user?.role}
            </span>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 min-w-0 w-full p-3.5 sm:p-5 lg:p-6 pb-10 overflow-y-auto overflow-x-hidden no-scrollbar max-w-[1440px]">
          <AnimatedRouteOutlet />
        </main>
      </div>
    </div>
  );
}

function AnimatedRouteOutlet() {
  const location = useLocation();
  return (
    <motion.div
      key={location.pathname}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.22, ease: [0.16, 1, 0.3, 1] }}
    >
      <Outlet />
    </motion.div>
  );
}
