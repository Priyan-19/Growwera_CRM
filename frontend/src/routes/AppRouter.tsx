import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "@/layouts/AppLayout";
import { useAuth } from "@/hooks/useAuth";
import { DashboardSkeleton, Skeleton } from "@/components/ui/skeleton";
import { LoginPage } from "@/features/auth/LoginPage";
import { DashboardPage } from "@/features/dashboard/DashboardPage";
import { LeadsPage } from "@/features/leads/LeadsPage";
import { CustomersPage } from "@/features/customers/CustomersPage";
import { SalesPage } from "@/features/sales/SalesPage";
import { ServicesPage } from "@/features/services/ServicesPage";
import { ProjectsPage } from "@/features/projects/ProjectsPage";
import { TasksPage } from "@/features/tasks/TasksPage";
import { EmployeesPage } from "@/features/employees/EmployeesPage";
import { FinancePage } from "@/features/finance/FinancePage";
import { CommunicationPage } from "@/features/communication/CommunicationPage";
import { ReportsPage } from "@/features/reports/ReportsPage";
import { UsersPage } from "@/features/users/UsersPage";
import { SettingsPage } from "@/features/settings/SettingsPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, initializing } = useAuth();
  if (initializing) {
    return (
      <div className="min-h-screen bg-[#F8FAFC] flex flex-col">
        <div className="h-14 bg-[#FFFFFF] border-b border-[#E2E8F0] px-6 flex items-center justify-between">
          <Skeleton className="h-7 w-36" />
          <div className="flex items-center gap-3">
            <Skeleton className="h-8 w-8 rounded-[4px]" />
            <Skeleton className="h-8 w-28 rounded-[4px]" />
          </div>
        </div>
        <div className="flex flex-1">
          <div className="hidden lg:block w-60 bg-[#FFFFFF] border-r border-[#E2E8F0] p-4 space-y-2">
            {Array.from({ length: 10 }).map((_, i) => (
              <Skeleton key={i} className="h-8 w-full rounded-[4px]" />
            ))}
          </div>
          <div className="flex-1 p-6 max-w-[1440px]">
            <DashboardSkeleton />
          </div>
        </div>
      </div>
    );
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export function AppRouter() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="leads" element={<LeadsPage />} />
        <Route path="customers" element={<CustomersPage />} />
        <Route path="sales" element={<SalesPage />} />
        <Route path="services" element={<ServicesPage />} />
        <Route path="projects" element={<ProjectsPage />} />
        <Route path="tasks" element={<TasksPage />} />
        <Route path="employees" element={<EmployeesPage />} />
        <Route path="finance" element={<FinancePage />} />
        <Route path="communication" element={<CommunicationPage />} />
        <Route path="reports" element={<ReportsPage />} />
        <Route path="users" element={<UsersPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>
    </Routes>
  );
}
