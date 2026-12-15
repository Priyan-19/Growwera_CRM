import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Calendar, Plus, Receipt, Wallet, Users, FolderKanban } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { DashboardSkeleton } from "@/components/ui/skeleton";
import { StaggerContainer, StaggerItem } from "@/components/MotionPrimitives";

interface DashboardOverview {
  total_leads: number;
  new_leads: number;
  active_customers: number;
  active_projects: number;
  completed_projects: number;
  invoiced_revenue: string;
  received_payments: string;
  outstanding_payments: string;
  total_expenses: string;
  overdue_invoices: number;
  pending_tasks: number;
  overdue_tasks: number;
  upcoming_follow_ups: number;
  lead_pipeline_summary: { status: string; count: number }[];
  project_status_summary: { status: string; count: number }[];
  recent_activities: { id: string; activity_type: string; subject: string; activity_at: string }[];
}

interface MonthlyRevenueRow {
  month: string;
  invoiced: number;
  collected: number;
}

const CHART_COLORS = ["#0F172A", "#F7B500", "#15803D", "#0284C7", "#64748B", "#B91C1C"];

export function DashboardPage() {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [monthlyRevenue, setMonthlyRevenue] = useState<MonthlyRevenueRow[]>([]);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const qs = params.toString() ? `?${params.toString()}` : "";
    Promise.all([
      apiRequest<DashboardOverview>(`/dashboard/overview/${qs}`),
      apiRequest<{ rows: { month: string; invoiced: string; collected: string }[] }>(
        `/reports/monthly-revenue/${qs}`,
      ).catch(() => ({ rows: [] })),
    ])
      .then(([res, revRes]) => {
        if (active) {
          setData(res);
          setMonthlyRevenue(
            (revRes.rows ?? []).map((r) => ({
              month: r.month,
              invoiced: Number(r.invoiced) || 0,
              collected: Number(r.collected) || 0,
            })),
          );
          setError(null);
        }
      })
      .catch((err: Error) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [dateFrom, dateTo]);

  const financialChartData = data
    ? [
        { name: "Invoiced", amount: Number(data.invoiced_revenue) || 0, color: "#0F172A" },
        { name: "Received", amount: Number(data.received_payments) || 0, color: "#15803D" },
        { name: "Outstanding", amount: Number(data.outstanding_payments) || 0, color: "#F7B500" },
        { name: "Expenses", amount: Number(data.total_expenses) || 0, color: "#B91C1C" },
      ]
    : [];

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Dashboard"
        title="Agency Overview"
        subtitle="Real-time operational, pipeline, and financial metrics"
        actions={
          <>
            <div className="grid grid-cols-[auto_1fr_auto_1fr] sm:flex items-center gap-2 bg-[#FFFFFF] border border-[#E2E8F0] rounded-[6px] px-3 h-10 sm:h-9 w-full sm:w-auto shadow-xs">
              <Calendar className="w-4 h-4 text-[#475569] shrink-0" aria-hidden="true" />
              <input
                type="date"
                aria-label="From date"
                value={dateFrom}
                onChange={(e) => setDateFrom(e.target.value)}
                className="border-0 p-0 bg-transparent font-mono-num text-xs text-[#0F172A] focus:outline-none min-w-0"
              />
              <span className="text-xs text-[#475569]">to</span>
              <input
                type="date"
                aria-label="To date"
                value={dateTo}
                onChange={(e) => setDateTo(e.target.value)}
                className="border-0 p-0 bg-transparent font-mono-num text-xs text-[#0F172A] focus:outline-none min-w-0"
              />
            </div>
            <Link
              to="/leads"
              className="inline-flex items-center justify-center gap-1.5 px-4 h-9 rounded-[6px] bg-[#0F172A] text-[#FFFFFF] text-[13px] font-semibold hover:bg-[#1E293B] shadow-xs transition-all active:scale-[0.98] w-full sm:w-auto"
            >
              <Plus className="w-4 h-4" aria-hidden="true" />
              New Lead
            </Link>
          </>
        }
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      {loading || !data ? (
        <DashboardSkeleton />
      ) : (
        <>
          {/* 4 Primary KPI Cards */}
          <StaggerContainer className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
            <StaggerItem>
              <Card className="hover:-translate-y-0.5 hover:shadow-md hover:border-[#CBD5E1]">
                <CardContent className="flex flex-col justify-between gap-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold tracking-wide text-[#475569] uppercase">Invoiced Revenue</span>
                    <div className="w-9 h-9 rounded-[8px] bg-[#F1F5F9] flex items-center justify-center">
                      <Receipt className="w-4 h-4 text-[#0F172A]" aria-hidden="true" />
                    </div>
                  </div>
                  <p className="font-headline text-[26px] leading-tight font-bold text-[#0F172A] font-mono-num">
                    ₹{data.invoiced_revenue}
                  </p>
                  <div className="flex items-center justify-between pt-2 border-t border-[#F1F5F9] text-xs">
                    <span className="text-[#475569]">Expenses: ₹{data.total_expenses}</span>
                    <Link to="/finance" className="font-semibold text-[#904D00] hover:underline">
                      View →
                    </Link>
                  </div>
                </CardContent>
              </Card>
            </StaggerItem>

            <StaggerItem>
              <Card className="hover:-translate-y-0.5 hover:shadow-md hover:border-[#CBD5E1]">
                <CardContent className="flex flex-col justify-between gap-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold tracking-wide text-[#475569] uppercase">Received Payments</span>
                    <div className="w-9 h-9 rounded-[8px] bg-[#DCFCE7] flex items-center justify-center">
                      <Wallet className="w-4 h-4 text-[#15803D]" aria-hidden="true" />
                    </div>
                  </div>
                  <p className="font-headline text-[26px] leading-tight font-bold text-[#0F172A] font-mono-num">
                    ₹{data.received_payments}
                  </p>
                  <div className="flex items-center justify-between pt-2 border-t border-[#F1F5F9] text-xs">
                    <span className="text-[#475569] font-mono-num">Due: ₹{data.outstanding_payments}</span>
                    <Link to="/finance" className="font-semibold text-[#B91C1C] hover:underline font-mono-num">
                      {data.overdue_invoices} overdue
                    </Link>
                  </div>
                </CardContent>
              </Card>
            </StaggerItem>

            <StaggerItem>
              <Card className="hover:-translate-y-0.5 hover:shadow-md hover:border-[#CBD5E1]">
                <CardContent className="flex flex-col justify-between gap-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold tracking-wide text-[#475569] uppercase">Leads / Customers</span>
                    <div className="w-9 h-9 rounded-[8px] bg-[#FEF3C7] flex items-center justify-center">
                      <Users className="w-4 h-4 text-[#904D00]" aria-hidden="true" />
                    </div>
                  </div>
                  <p className="font-headline text-[26px] leading-tight font-bold text-[#0F172A] font-mono-num">
                    {data.total_leads} / {data.active_customers}
                  </p>
                  <div className="pt-2 border-t border-[#F1F5F9] text-xs text-[#475569] font-mono-num">
                    New: {data.new_leads} • Follow-ups: {data.upcoming_follow_ups}
                  </div>
                </CardContent>
              </Card>
            </StaggerItem>

            <StaggerItem>
              <Card className="hover:-translate-y-0.5 hover:shadow-md hover:border-[#CBD5E1]">
                <CardContent className="flex flex-col justify-between gap-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold tracking-wide text-[#475569] uppercase">Projects / Tasks</span>
                    <div className="w-9 h-9 rounded-[8px] bg-[#F1F5F9] flex items-center justify-center">
                      <FolderKanban className="w-4 h-4 text-[#0F172A]" aria-hidden="true" />
                    </div>
                  </div>
                  <p className="font-headline text-[26px] leading-tight font-bold text-[#0F172A] font-mono-num">
                    {data.active_projects} / {data.pending_tasks}
                  </p>
                  <div className="pt-2 border-t border-[#F1F5F9] text-xs text-[#B91C1C] font-mono-num">
                    Overdue: {data.overdue_tasks} tasks • Completed: {data.completed_projects}
                  </div>
                </CardContent>
              </Card>
            </StaggerItem>
          </StaggerContainer>

          {/* Pipeline Bar Chart & Project Status Donut Chart */}
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <Card className="lg:col-span-7">
              <CardHeader className="flex items-center justify-between">
                <div>
                  <h2 className="text-[15px] font-semibold text-[#0F172A]">Lead Pipeline by Stage</h2>
                  <p className="text-xs text-[#475569]">{data.total_leads} active leads in database</p>
                </div>
                <Link to="/leads" className="text-xs font-semibold text-[#904D00] hover:underline">
                  Leads →
                </Link>
              </CardHeader>
              <CardContent>
                {data.lead_pipeline_summary.length === 0 ? (
                  <div className="text-xs text-[#475569]">No leads recorded yet.</div>
                ) : (
                  <div className="h-56 sm:h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={data.lead_pipeline_summary} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                        <XAxis
                          dataKey="status"
                          tickFormatter={(v) => formatLabel(String(v))}
                          tick={{ fontSize: 10, fill: "#475569" }}
                          interval={0}
                          angle={-15}
                          textAnchor="end"
                          height={42}
                        />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#475569" }} />
                        <Tooltip
                          labelFormatter={(v) => formatLabel(String(v))}
                          contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }}
                        />
                        <Bar dataKey="count" name="Leads" radius={[4, 4, 0, 0]}>
                          {data.lead_pipeline_summary.map((entry) => (
                            <Cell
                              key={entry.status}
                              fill={
                                entry.status === "WON" || entry.status === "NEGOTIATION"
                                  ? "#F7B500"
                                  : "#0F172A"
                              }
                            />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </CardContent>
            </Card>

            <Card className="lg:col-span-5">
              <CardHeader className="flex items-center justify-between">
                <div>
                  <h2 className="text-[15px] font-semibold text-[#0F172A]">Project Status</h2>
                  <p className="text-xs text-[#475569]">
                    {data.active_projects + data.completed_projects} tracked projects
                  </p>
                </div>
                <Link to="/projects" className="text-xs font-semibold text-[#904D00] hover:underline">
                  Projects →
                </Link>
              </CardHeader>
              <CardContent>
                {data.project_status_summary.length === 0 ? (
                  <div className="text-xs text-[#475569]">No projects recorded yet.</div>
                ) : (
                  <div className="h-56 sm:h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={data.project_status_summary}
                          dataKey="count"
                          nameKey="status"
                          cx="50%"
                          cy="45%"
                          innerRadius={48}
                          outerRadius={78}
                          paddingAngle={3}
                        >
                          {data.project_status_summary.map((entry, idx) => (
                            <Cell
                              key={entry.status}
                              fill={CHART_COLORS[idx % CHART_COLORS.length]}
                            />
                          ))}
                        </Pie>
                        <Tooltip
                          formatter={(value, name) => [value, formatLabel(String(name))]}
                          contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }}
                        />
                        <Legend
                          formatter={(value) => formatLabel(String(value))}
                          wrapperStyle={{ fontSize: 11 }}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </CardContent>
            </Card>
          </section>

          {/* Monthly Revenue Trend & Financial Snapshot */}
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <Card className="lg:col-span-7">
              <CardHeader className="flex items-center justify-between">
                <div>
                  <h2 className="text-[15px] font-semibold text-[#0F172A]">Monthly Revenue vs Collections</h2>
                  <p className="text-xs text-[#475569]">Invoiced and collected amounts over time</p>
                </div>
                <Link to="/reports" className="text-xs font-semibold text-[#904D00] hover:underline">
                  Reports →
                </Link>
              </CardHeader>
              <CardContent>
                {monthlyRevenue.length === 0 ? (
                  <div className="text-xs text-[#475569]">No monthly invoice data recorded yet.</div>
                ) : (
                  <div className="h-60 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={monthlyRevenue} margin={{ top: 8, right: 12, left: 0, bottom: 4 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                        <XAxis dataKey="month" tick={{ fontSize: 11, fill: "#475569" }} />
                        <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
                        <Tooltip
                          formatter={(value, name) => [value, formatLabel(String(name))]}
                          contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }}
                        />
                        <Legend
                          formatter={(value) => formatLabel(String(value))}
                          wrapperStyle={{ fontSize: 11 }}
                        />
                        <Area
                          type="monotone"
                          dataKey="invoiced"
                          name="Invoiced (₹)"
                          stroke="#0F172A"
                          fill="#0F172A"
                          fillOpacity={0.12}
                        />
                        <Area
                          type="monotone"
                          dataKey="collected"
                          name="Collected (₹)"
                          stroke="#15803D"
                          fill="#15803D"
                          fillOpacity={0.15}
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </CardContent>
            </Card>

            <Card className="lg:col-span-5">
              <CardHeader className="flex items-center justify-between">
                <div>
                  <h2 className="text-[15px] font-semibold text-[#0F172A]">Financial Breakdown</h2>
                  <p className="text-xs text-[#475569]">Revenue, payments, due, and expenses</p>
                </div>
                <Link to="/finance" className="text-xs font-semibold text-[#904D00] hover:underline">
                  Finance →
                </Link>
              </CardHeader>
              <CardContent>
                <div className="h-56 sm:h-60 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={financialChartData} margin={{ top: 8, right: 12, left: 0, bottom: 4 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                      <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#475569" }} />
                      <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
                      <Tooltip contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }} />
                      <Bar dataKey="amount" name="Amount (₹)" radius={[4, 4, 0, 0]}>
                        {financialChartData.map((entry) => (
                          <Cell key={entry.name} fill={entry.color} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>
          </section>

          {/* Recent Activities Table */}
          <Card className="overflow-hidden">
            <CardHeader className="flex items-center justify-between">
              <h2 className="text-[15px] font-semibold text-[#0F172A]">Recent Activities</h2>
              <Link to="/communication" className="text-xs font-semibold text-[#904D00] hover:underline">
                Full Log →
              </Link>
            </CardHeader>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[520px] text-left border-collapse">
                <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                  <tr>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Type</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Summary</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider text-right">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                  {data.recent_activities.length === 0 ? (
                    <tr>
                      <td colSpan={3} className="px-5 py-8 text-center text-xs text-[#475569]">
                        No recent activities logged.
                      </td>
                    </tr>
                  ) : (
                    data.recent_activities.map((a) => (
                      <tr key={a.id} className="hover:bg-[#F8FAFC]">
                        <td className="px-5 py-3.5"><Badge>{formatLabel(a.activity_type)}</Badge></td>
                        <td className="px-5 py-3.5 text-[#0F172A] font-medium">{a.subject}</td>
                        <td className="px-5 py-3.5 text-right font-mono-num text-xs text-[#475569]">
                          {new Date(a.activity_at).toLocaleDateString()}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}
