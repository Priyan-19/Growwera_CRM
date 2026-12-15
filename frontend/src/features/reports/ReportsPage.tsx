import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiDownload, apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { TableCardSkeleton } from "@/components/ui/skeleton";

const CHART_COLORS = ["#0F172A", "#F7B500", "#15803D", "#0284C7", "#64748B", "#B91C1C"];

const REPORTS = [
  { key: "lead-sources", label: "Lead Sources" },
  { key: "sales-pipeline", label: "Sales Pipeline" },
  { key: "monthly-revenue", label: "Monthly Revenue" },
  { key: "revenue-by-customer", label: "Revenue by Customer" },
  { key: "expenses", label: "Expenses by Category" },
  { key: "outstanding-payments", label: "Outstanding Payments" },
  { key: "project-completion", label: "Project Completion" },
  { key: "renewals", label: "Upcoming Renewals" },
] as const;

export function ReportsPage() {
  const [selected, setSelected] = useState<string>("outstanding-payments");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  function loadReport() {
    setLoading(true);
    const params = new URLSearchParams();
    if (dateFrom) params.set("date_from", dateFrom);
    if (dateTo) params.set("date_to", dateTo);
    const qs = params.toString() ? `?${params.toString()}` : "";
    apiRequest<{ rows: Record<string, unknown>[] }>(`/reports/${selected}/${qs}`)
      .then((res) => {
        setRows(res.rows ?? []);
        setError(null);
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    loadReport();
  }, [selected, dateFrom, dateTo]);

  const columns = rows.length > 0 ? Object.keys(rows[0]) : [];
  const chartData = rows.map((r) => {
    const entry: Record<string, string | number> = {};
    for (const [k, v] of Object.entries(r)) {
      const n = Number(v);
      entry[k] = typeof v === "number" || (typeof v === "string" && v !== "" && !Number.isNaN(n) && !k.includes("date") && !k.includes("month"))
        ? n
        : String(v ?? "");
    }
    return entry;
  });

  function renderReportChart() {
    if (chartData.length === 0) return null;

    if (selected === "monthly-revenue") {
      return (
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
            <XAxis dataKey="month" tick={{ fontSize: 11, fill: "#475569" }} />
            <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
            <Tooltip contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Line type="monotone" dataKey="invoiced" name="Invoiced (₹)" stroke="#0F172A" strokeWidth={2} />
            <Line type="monotone" dataKey="collected" name="Collected (₹)" stroke="#15803D" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      );
    }

    if (selected === "lead-sources" || selected === "expenses" || selected === "project-completion") {
      const nameKey = selected === "lead-sources" ? "source" : selected === "expenses" ? "category" : "status";
      const valKey = selected === "expenses" ? "total_amount" : "count";
      return (
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              dataKey={valKey}
              nameKey={nameKey}
              cx="50%"
              cy="46%"
              innerRadius={52}
              outerRadius={84}
              paddingAngle={3}
            >
              {chartData.map((_, idx) => (
                <Cell key={idx} fill={CHART_COLORS[idx % CHART_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
          </PieChart>
        </ResponsiveContainer>
      );
    }

    const barConfig: Record<string, { x: string; bars: { key: string; name: string; color: string }[] }> = {
      "sales-pipeline": {
        x: "stage",
        bars: [{ key: "total_value", name: "Total Value (₹)", color: "#0F172A" }],
      },
      "revenue-by-customer": {
        x: "customer",
        bars: [
          { key: "invoiced", name: "Invoiced (₹)", color: "#0F172A" },
          { key: "outstanding", name: "Outstanding (₹)", color: "#F7B500" },
        ],
      },
      "outstanding-payments": {
        x: "invoice_number",
        bars: [
          { key: "total_amount", name: "Total (₹)", color: "#0F172A" },
          { key: "balance_due", name: "Balance Due (₹)", color: "#B91C1C" },
        ],
      },
      renewals: {
        x: "customer",
        bars: [{ key: "agreed_price", name: "Agreed Price (₹)", color: "#15803D" }],
      },
    };
    const cfg = barConfig[selected];
    if (!cfg) return null;

    return (
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
          <XAxis dataKey={cfg.x} tick={{ fontSize: 11, fill: "#475569" }} />
          <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
          <Tooltip contentStyle={{ fontSize: 12, borderRadius: 4, borderColor: "#E2E8F0" }} />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          {cfg.bars.map((b) => (
            <Bar key={b.key} dataKey={b.key} name={b.name} fill={b.color} radius={[4, 4, 0, 0]} />
          ))}
        </BarChart>
      </ResponsiveContainer>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Reports"
        title="Reports & Analytics"
        subtitle="Operational and financial reports with CSV export"
        actions={
          <Button
            variant="accent"
            onClick={() => void apiDownload(`/reports/${selected}/?export=csv`, `${selected}.csv`)}
          >
            Export CSV
          </Button>
        }
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <Card>
        <CardContent className="flex flex-wrap items-end gap-4">
          <label className="flex flex-col gap-1 flex-1 min-w-[200px]">
            <span className="text-xs font-semibold text-[#475569] uppercase">Report Type</span>
            <select
              aria-label="Select report"
              value={selected}
              onChange={(e) => setSelected(e.target.value)}
              className="h-10 border border-[#E2E8F0] bg-[#FFFFFF] rounded-[6px] px-3.5 text-base sm:text-[13px] text-[#0F172A]"
            >
              {REPORTS.map((r) => <option key={r.key} value={r.key}>{r.label}</option>)}
            </select>
          </label>
          <label className="flex flex-col gap-1 w-full sm:w-auto">
            <span className="text-xs font-semibold text-[#475569] uppercase">From</span>
            <input
              type="date"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
              className="h-10 border border-[#E2E8F0] bg-[#FFFFFF] rounded-[6px] px-3.5 font-mono-num text-base sm:text-xs text-[#0F172A]"
            />
          </label>
          <label className="flex flex-col gap-1 w-full sm:w-auto">
            <span className="text-xs font-semibold text-[#475569] uppercase">To</span>
            <input
              type="date"
              value={dateTo}
              onChange={(e) => setDateTo(e.target.value)}
              className="h-10 border border-[#E2E8F0] bg-[#FFFFFF] rounded-[6px] px-3.5 font-mono-num text-base sm:text-xs text-[#0F172A]"
            />
          </label>
        </CardContent>
      </Card>

      {loading ? (
        <TableCardSkeleton rows={6} cols={4} />
      ) : (
        <>
          {rows.length > 0 && (
            <Card>
              <CardHeader>
                <h2 className="text-[15px] font-semibold text-[#0F172A]">
                  {REPORTS.find((r) => r.key === selected)?.label ?? "Report"} Visualization
                </h2>
              </CardHeader>
              <CardContent>
                <div className="h-60 sm:h-72 w-full">{renderReportChart()}</div>
              </CardContent>
            </Card>
          )}
          <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          {rows.length === 0 ? (
            <div className="p-8 text-center text-xs text-[#475569]">No data available for this report.</div>
          ) : (
            <table className="w-full min-w-[540px] text-left border-collapse">
              <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                <tr>
                  {columns.map((c) => (
                    <th key={c} className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">
                      {c.replace(/_/g, " ")}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                {rows.map((r, idx) => (
                  <tr key={idx} className="hover:bg-[#F8FAFC]">
                    {columns.map((c) => (
                      <td key={c} className="px-5 py-3.5 text-[#0F172A] font-mono-num">
                        {r[c] == null
                          ? "—"
                          : typeof r[c] === "string" && /^[A-Z0-9]+(_[A-Z0-9]+)+$/.test(String(r[c]))
                            ? formatLabel(String(r[c]))
                            : String(r[c])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </Card>
        </>
      )}
    </div>
  );
}
