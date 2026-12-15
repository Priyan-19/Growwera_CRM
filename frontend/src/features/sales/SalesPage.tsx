import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton, TableRowsSkeleton } from "@/components/ui/skeleton";
import { StaggerContainer, StaggerItem } from "@/components/MotionPrimitives";

interface Deal {
  id: string;
  title: string;
  stage: string;
  expected_value: string;
  probability: number;
}

interface Proposal {
  id: string;
  title: string;
  version: number;
  status: string;
  subtotal: string;
  discount_amount: string;
  tax_amount: string;
  total_amount: string;
}

export function SalesPage() {
  const [deals, setDeals] = useState<Deal[]>([]);
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [selectedProposal, setSelectedProposal] = useState<Proposal | null>(null);
  const [title, setTitle] = useState("");
  const [value, setValue] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAll() {
    setLoading(true);
    try {
      const [dRes, pRes] = await Promise.all([
        apiRequest<{ results: Deal[] }>("/sales/deals/"),
        apiRequest<{ results: Proposal[] }>("/sales/proposals/"),
      ]);
      setDeals(dRes.results ?? []);
      const pList = pRes.results ?? [];
      setProposals(pList);
      if (pList.length > 0 && !selectedProposal) setSelectedProposal(pList[0]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load sales data");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function handleCreateDeal(e: FormEvent) {
    e.preventDefault();
    try {
      await apiRequest("/sales/deals/", {
        method: "POST",
        body: JSON.stringify({ title, expected_value: value || "0.00" }),
      });
      setTitle("");
      setValue("");
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create deal");
    }
  }

  async function acceptProposal(id: string) {
    try {
      await apiRequest(`/sales/proposals/${id}/accept/`, {
        method: "POST",
        body: JSON.stringify({ create_contract: true, create_services: true }),
      });
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to accept proposal");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Sales"
        title="Sales, Deals & Proposals"
        subtitle="Manage opportunities, quotations, versioned proposals, and contracts"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <Card>
        <CardContent>
          <form onSubmit={handleCreateDeal} className="flex flex-col sm:flex-row flex-wrap gap-3">
            <Input placeholder="New deal title *" required value={title} onChange={(e) => setTitle(e.target.value)} className="w-full sm:max-w-xs" />
            <Input placeholder="Expected value (INR)" type="number" step="0.01" value={value} onChange={(e) => setValue(e.target.value)} className="w-full sm:max-w-[180px]" />
            <Button type="submit" className="w-full sm:w-auto">Create Deal</Button>
          </form>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4 items-start">
        <Card className="xl:col-span-7 overflow-hidden">
          <div className="p-4 border-b border-[#E2E8F0] flex items-center justify-between">
            <h2 className="text-[15px] font-semibold text-[#0F172A]">Active Deals ({deals.length})</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                <tr>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Deal</th>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Value</th>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Stage</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                {loading ? (
                  <TableRowsSkeleton rows={5} cols={3} />
                ) : deals.length === 0 ? (
                  <tr><td colSpan={3} className="px-4 py-6 text-center text-xs text-[#475569]">No deals recorded.</td></tr>
                ) : (
                  deals.map((d) => (
                    <tr key={d.id} className="hover:bg-[#F1F5F9]">
                      <td className="px-4 py-2.5 font-semibold text-[#0F172A]">{d.title}</td>
                      <td className="px-4 py-2.5 text-right font-mono-num">₹{d.expected_value}</td>
                      <td className="px-4 py-2.5">
                        <Badge tone={d.stage === "WON" ? "success" : "accent"}>{formatLabel(d.stage)}</Badge>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>

        <Card className="xl:col-span-5">
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
              <h2 className="text-[15px] font-semibold text-[#0F172A]">Proposals ({proposals.length})</h2>
            </div>
            {loading ? (
              <div className="space-y-3">
                {Array.from({ length: 3 }).map((_, idx) => (
                  <div key={idx} className="p-3 rounded-[4px] border border-[#E2E8F0] bg-[#F8FAFC] space-y-2">
                    <Skeleton className="h-3.5 w-40" />
                    <Skeleton className="h-3 w-24" />
                  </div>
                ))}
              </div>
            ) : proposals.length === 0 ? (
              <div className="text-xs text-[#475569]">No proposals created yet.</div>
            ) : (
              <StaggerContainer className="space-y-3">
                {proposals.map((p) => (
                  <StaggerItem key={p.id}>
                    <div className="p-3 rounded-[4px] border border-[#E2E8F0] bg-[#F8FAFC] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <div>
                        <div className="font-semibold text-xs text-[#0F172A]">{p.title} (v{p.version})</div>
                        <div className="font-mono-num text-xs text-[#475569] mt-0.5">Total: ₹{p.total_amount}</div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge tone={p.status === "ACCEPTED" ? "success" : "warning"}>{formatLabel(p.status)}</Badge>
                        {(p.status === "DRAFT" || p.status === "SENT") && (
                          <Button size="sm" variant="accent" onClick={() => void acceptProposal(p.id)}>
                            Accept
                          </Button>
                        )}
                      </div>
                    </div>
                  </StaggerItem>
                ))}
              </StaggerContainer>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
