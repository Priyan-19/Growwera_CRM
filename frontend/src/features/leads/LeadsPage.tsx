import { useEffect, useState, type FormEvent } from "react";
import { Plus } from "lucide-react";
import { apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { TableRowsSkeleton } from "@/components/ui/skeleton";
import { AnimatedCollapse } from "@/components/MotionPrimitives";

interface Lead {
  id: string;
  name: string;
  company_name: string;
  email: string;
  phone: string;
  priority: string;
  status: string;
  expected_budget: string | null;
  follow_up_date: string | null;
  notes: string;
  converted_customer: string | null;
}

const LEAD_STATUSES = ["NEW", "CONTACTED", "QUALIFIED", "PROPOSAL_SENT", "NEGOTIATION", "WON", "LOST"];

export function LeadsPage() {
  const [leads, setLeads] = useState<Lead[]>([]);
  const [selected, setSelected] = useState<Lead | null>(null);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCreate, setShowCreate] = useState(false);

  const [name, setName] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [budget, setBudget] = useState("");
  const [followUpDate, setFollowUpDate] = useState("");

  async function loadLeads() {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (search) params.set("search", search);
      if (statusFilter) params.set("status", statusFilter);
      const res = await apiRequest<{ results: Lead[] }>(`/leads/?${params.toString()}`);
      const list = res.results ?? [];
      setLeads(list);
      if (selected) {
        const refreshed = list.find((l) => l.id === selected.id) ?? null;
        setSelected(refreshed);
      } else if (list.length > 0) {
        setSelected(list[0]);
      }
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load leads");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadLeads();
  }, [search, statusFilter]);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    try {
      await apiRequest("/leads/", {
        method: "POST",
        body: JSON.stringify({
          name,
          company_name: companyName,
          email,
          phone,
          expected_budget: budget || null,
          follow_up_date: followUpDate || null,
        }),
      });
      setName("");
      setCompanyName("");
      setEmail("");
      setPhone("");
      setBudget("");
      setFollowUpDate("");
      setShowCreate(false);
      await loadLeads();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create lead");
    }
  }

  async function handleStatusChange(id: string, newStatus: string) {
    await apiRequest(`/leads/${id}/`, {
      method: "PATCH",
      body: JSON.stringify({ status: newStatus }),
    });
    await loadLeads();
  }

  async function handleConvert(id: string) {
    try {
      await apiRequest(`/leads/${id}/convert/`, {
        method: "POST",
        body: JSON.stringify({}),
      });
      await loadLeads();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Conversion failed");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Leads"
        title="Leads Pipeline & Qualification"
        subtitle="Manage prospective clients, follow-ups, and customer conversions"
        actions={
          <Button onClick={() => setShowCreate((v) => !v)}>
            <Plus className="w-4 h-4" aria-hidden="true" />
            {showCreate ? "Close Form" : "Create Lead"}
          </Button>
        }
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <AnimatedCollapse open={showCreate}>
        <Card>
          <CardHeader>
            <h2 className="text-sm font-semibold text-[#0F172A]">Create Lead</h2>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <Input placeholder="Contact name *" required value={name} onChange={(e) => setName(e.target.value)} />
              <Input placeholder="Company name" value={companyName} onChange={(e) => setCompanyName(e.target.value)} />
              <Input placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
              <Input placeholder="Phone" value={phone} onChange={(e) => setPhone(e.target.value)} />
              <Input placeholder="Expected budget (INR)" type="number" step="0.01" value={budget} onChange={(e) => setBudget(e.target.value)} />
              <Input type="date" aria-label="Follow-up date" value={followUpDate} onChange={(e) => setFollowUpDate(e.target.value)} />
              <div className="md:col-span-3 flex justify-end">
                <Button type="submit" variant="accent">Save Lead</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </AnimatedCollapse>

      {/* Split Workspace: Lead Table + Lead Detail Inspector */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
        <Card className="xl:col-span-8 overflow-hidden">
          <div className="p-5 border-b border-[#E2E8F0] flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2.5 w-full sm:w-auto">
              <Input
                type="search"
                placeholder="Search lead or company..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full sm:w-64 bg-[#F8FAFC]"
              />
              <select
                aria-label="Filter by status"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="w-full sm:w-auto h-10 rounded-[6px] border border-[#E2E8F0] bg-[#FFFFFF] px-3.5 text-base sm:text-[13px] text-[#0F172A]"
              >
                <option value="">All Statuses</option>
                {LEAD_STATUSES.map((s) => (
                  <option key={s} value={s}>{formatLabel(s)}</option>
                ))}
              </select>
            </div>
            <span className="text-xs font-semibold text-[#475569] bg-[#F1F5F9] px-2.5 py-1 rounded-full font-mono-num">
              {leads.length} leads
            </span>
          </div>

            <div className="overflow-x-auto">
              <table className="w-full min-w-[580px] text-left border-collapse">
                <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                  <tr>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Lead / Company</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider text-right">Budget</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider">Status</th>
                    <th className="px-5 py-3 text-xs font-semibold text-[#475569] uppercase tracking-wider text-right">Follow-Up</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                  {loading ? (
                    <TableRowsSkeleton rows={6} cols={4} />
                  ) : leads.length === 0 ? (
                    <tr><td colSpan={4} className="px-5 py-8 text-center text-xs text-[#475569]">No leads found.</td></tr>
                  ) : (
                    leads.map((lead) => (
                      <tr
                        key={lead.id}
                        onClick={() => setSelected(lead)}
                        className={`cursor-pointer transition-colors ${selected?.id === lead.id ? "bg-[#F1F5F9] border-l-2 border-l-[#F7B500]" : "hover:bg-[#F8FAFC]"
                          }`}
                      >
                        <td className="px-5 py-3.5">
                          <p className="font-semibold text-[#0F172A]">{lead.name}</p>
                          <p className="text-xs text-[#475569] mt-0.5">{lead.company_name || "Individual"}</p>
                        </td>
                        <td className="px-5 py-3.5 text-right font-mono-num font-medium text-[#0F172A]">
                          {lead.expected_budget ? `₹${lead.expected_budget}` : "—"}
                        </td>
                        <td className="px-5 py-3.5" onClick={(e) => e.stopPropagation()}>
                          <select
                            aria-label={`Status for ${lead.name}`}
                            value={lead.status}
                            onChange={(e) => void handleStatusChange(lead.id, e.target.value)}
                            className="h-8 border border-[#E2E8F0] rounded-[6px] px-2.5 text-xs font-medium bg-[#FFFFFF] text-[#0F172A]"
                          >
                            {LEAD_STATUSES.map((s) => (
                              <option key={s} value={s}>{formatLabel(s)}</option>
                            ))}
                          </select>
                        </td>
                        <td className="px-5 py-3.5 text-right font-mono-num text-xs text-[#475569]">
                          {lead.follow_up_date || "—"}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
        </Card>

        {/* Lead Detail Inspector */}
        <Card className="xl:col-span-4 xl:sticky xl:top-20">
          <CardContent className="flex flex-col gap-5">
            {!selected ? (
              <div className="py-6 text-center text-xs text-[#475569]">Select a lead to inspect details and convert to a customer.</div>
            ) : (
              <>
                <div className="flex items-start justify-between gap-3 pb-4 border-b border-[#E2E8F0]">
                  <div>
                    <span className="font-mono-num text-[11px] font-semibold uppercase tracking-wide text-[#475569]">
                      {formatLabel(selected.priority)} • {formatLabel(selected.status)}
                    </span>
                    <h2 className="font-headline text-xl font-bold text-[#0F172A] mt-0.5">{selected.name}</h2>
                    <p className="text-xs text-[#475569] mt-0.5">{selected.company_name || "Individual"}</p>
                  </div>
                  {selected.converted_customer ? (
                    <Badge tone="success">Converted</Badge>
                  ) : (
                    <Button variant="accent" size="sm" onClick={() => void handleConvert(selected.id)}>
                      Convert Lead
                    </Button>
                  )}
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div className="p-3 rounded-[8px] bg-[#F8FAFC] border border-[#E2E8F0]">
                    <p className="text-[#475569] mb-1">Phone</p>
                    <p className="font-mono-num font-semibold text-[#0F172A]">{selected.phone || "—"}</p>
                  </div>
                  <div className="p-3 rounded-[8px] bg-[#F8FAFC] border border-[#E2E8F0]">
                    <p className="text-[#475569] mb-1">Email</p>
                    <p className="truncate font-medium text-[#0F172A]">{selected.email || "—"}</p>
                  </div>
                  <div className="p-3 rounded-[8px] bg-[#F8FAFC] border border-[#E2E8F0]">
                    <p className="text-[#475569] mb-1">Est. Budget</p>
                    <p className="font-mono-num font-bold text-[#0F172A]">
                      {selected.expected_budget ? `₹${selected.expected_budget}` : "—"}
                    </p>
                  </div>
                  <div className="p-3 rounded-[8px] bg-[#F8FAFC] border border-[#E2E8F0]">
                    <p className="text-[#475569] mb-1">Follow-up</p>
                    <p className="font-mono-num font-semibold text-[#0F172A]">{selected.follow_up_date || "—"}</p>
                  </div>
                </div>

                {selected.notes && (
                  <div className="pt-3 border-t border-[#E2E8F0]">
                    <h3 className="text-xs font-semibold text-[#0F172A] mb-1.5">Notes</h3>
                    <p className="p-3 rounded-[8px] bg-[#F8FAFC] border border-[#E2E8F0] text-xs leading-relaxed text-[#334155]">
                      {selected.notes}
                    </p>
                  </div>
                )}
              </>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
