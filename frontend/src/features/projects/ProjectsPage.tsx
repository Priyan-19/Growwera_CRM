import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

interface Project {
  id: string;
  name: string;
  customer_name: string;
  status: string;
  priority: string;
  due_date: string | null;
  milestones: { id: string; title: string; status: string; due_date: string | null; amount: string | null }[];
}

interface CustomerOption {
  id: string;
  name: string;
}

export function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selected, setSelected] = useState<Project | null>(null);
  const [customers, setCustomers] = useState<CustomerOption[]>([]);
  const [name, setName] = useState("");
  const [customerId, setCustomerId] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAll() {
    setLoading(true);
    try {
      const [pRes, cRes] = await Promise.all([
        apiRequest<{ results: Project[] }>("/projects/"),
        apiRequest<{ results: CustomerOption[] }>("/customers/"),
      ]);
      const pList = pRes.results ?? [];
      setProjects(pList);
      if (pList.length > 0 && !selected) setSelected(pList[0]);
      setCustomers(cRes.results ?? []);
      if (cRes.results?.length && !customerId) setCustomerId(cRes.results[0].id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load projects");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    try {
      await apiRequest("/projects/", {
        method: "POST",
        body: JSON.stringify({ name, customer: customerId }),
      });
      setName("");
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create project");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Projects"
        title="Projects & Milestones"
        subtitle="Track delivery milestones, team assignments, templates, and approvals"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <Card>
        <CardContent>
          <form onSubmit={handleCreate} className="flex flex-col sm:flex-row flex-wrap gap-3">
            <Input placeholder="Project name *" required value={name} onChange={(e) => setName(e.target.value)} className="w-full sm:max-w-xs" />
            <select
              aria-label="Customer"
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              className="w-full sm:w-auto border border-[#E2E8F0] rounded-[4px] px-3 py-1.5 text-[13px] bg-[#FFFFFF]"
            >
              {customers.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <Button type="submit" disabled={!customerId} className="w-full sm:w-auto">Create Project</Button>
          </form>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4 items-start">
        <Card className="xl:col-span-5 overflow-hidden">
          <div className="px-4 py-3 border-b border-[#E2E8F0] font-semibold text-sm text-[#0F172A]">
            Projects ({projects.length})
          </div>
          <div className="divide-y divide-[#E2E8F0]">
            {loading ? (
              <div className="p-3.5 space-y-3">
                {Array.from({ length: 5 }).map((_, i) => (
                  <div key={i} className="space-y-1.5">
                    <Skeleton className="h-4 w-40" />
                    <Skeleton className="h-3 w-28" />
                  </div>
                ))}
              </div>
            ) : projects.length === 0 ? (
              <div className="p-4 text-xs text-[#475569]">No projects yet.</div>
            ) : (
              projects.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => setSelected(p)}
                  className={`w-full text-left p-3.5 transition-colors cursor-pointer ${selected?.id === p.id ? "bg-[#F1F5F9]" : "hover:bg-[#F1F5F9]/60"
                    }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-sm text-[#0F172A]">{p.name}</span>
                    <Badge tone={p.status === "COMPLETED" ? "success" : "accent"}>{formatLabel(p.status)}</Badge>
                  </div>
                  <div className="text-xs text-[#475569] mt-0.5">
                    {p.customer_name} • {p.priority} • {p.milestones.length} milestones
                  </div>
                </button>
              ))
            )}
          </div>
        </Card>

        <Card className="xl:col-span-7 overflow-hidden">
          {!selected ? (
            <CardContent className="text-xs text-[#475569] py-10 text-center">
              Select a project to inspect its milestones.
            </CardContent>
          ) : (
            <>
              <div className="p-5 border-b border-[#E2E8F0]">
                <span className="font-mono-num text-xs text-[#475569]">{formatLabel(selected.priority)} • {formatLabel(selected.status)}</span>
                <h2 className="font-headline text-lg font-semibold text-[#0F172A]">{selected.name}</h2>
                <p className="text-xs text-[#475569]">Customer: {selected.customer_name}</p>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                    <tr>
                      <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Milestone</th>
                      <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Due Date</th>
                      <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Approval</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                    {selected.milestones.length === 0 ? (
                      <tr><td colSpan={3} className="px-4 py-6 text-center text-xs text-[#475569]">No milestones added yet.</td></tr>
                    ) : (
                      selected.milestones.map((m) => (
                        <tr key={m.id} className="hover:bg-[#F1F5F9]">
                          <td className="px-4 py-2.5 font-semibold text-[#0F172A]">{m.title}</td>
                          <td className="px-4 py-2.5 font-mono-num text-xs text-[#475569]">{m.due_date || "—"}</td>
                          <td className="px-4 py-2.5">
                            <Badge tone={m.status === "APPROVED" ? "success" : "warning"}>{formatLabel(m.status)}</Badge>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </Card>
      </div>
    </div>
  );
}
