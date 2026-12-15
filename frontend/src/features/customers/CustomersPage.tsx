import { useEffect, useState, type FormEvent } from "react";
import { Plus } from "lucide-react";
import { apiRequest } from "@/api/client";
import { graphqlRequest } from "@/graphql/client";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { AnimatedCollapse, AnimatedTabContent } from "@/components/MotionPrimitives";

interface Customer {
  id: string;
  name: string;
  customer_type: string;
  email: string;
  phone: string;
  gstin: string;
  status: string;
}

interface Customer360 {
  id: string;
  name: string;
  email: string;
  phone: string;
  gstin: string;
  status: string;
  contacts: { id: string; firstName: string; lastName: string; email: string; phone: string; isPrimary: boolean }[];
  services: { id: string; name: string; status: string; agreedPrice: string }[];
  projects: { id: string; name: string; status: string; priority: string }[];
  invoices: { id: string; invoiceNumber: string; status: string; totalAmount: string; balanceDue: string }[];
}

export function CustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [selected, setSelected] = useState<Customer360 | null>(null);
  const [activeTab, setActiveTab] = useState<"overview" | "contacts" | "services" | "projects" | "invoices">("overview");
  const [search, setSearch] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [gstin, setGstin] = useState("");
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadCustomers() {
    setLoading(true);
    try {
      const qs = search ? `?search=${encodeURIComponent(search)}` : "";
      const res = await apiRequest<{ results: Customer[] }>(`/customers/${qs}`);
      setCustomers(res.results ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load customers");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadCustomers();
  }, [search]);

  async function openCustomer360(id: string) {
    setDetailLoading(true);
    try {
      const res = await graphqlRequest<{ customer: Customer360 }>(
        `query($id: ID!) {
          customer(id: $id) {
            id name email phone gstin status
            contacts { id firstName lastName email phone isPrimary }
            services { id name status agreedPrice }
            projects { id name status priority }
            invoices { id invoiceNumber status totalAmount balanceDue }
          }
        }`,
        { id },
      );
      setSelected(res.customer);
      setActiveTab("overview");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load Customer 360");
    } finally {
      setDetailLoading(false);
    }
  }

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    try {
      await apiRequest("/customers/", {
        method: "POST",
        body: JSON.stringify({ name, email, phone, gstin }),
      });
      setName("");
      setEmail("");
      setPhone("");
      setGstin("");
      setShowCreate(false);
      await loadCustomers();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create customer");
    }
  }

  const totalInvoiced = selected?.invoices.reduce((sum, i) => sum + Number(i.totalAmount), 0) ?? 0;
  const totalOutstanding = selected?.invoices.reduce((sum, i) => sum + Number(i.balanceDue), 0) ?? 0;
  const totalCollected = Math.max(0, totalInvoiced - totalOutstanding);

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Customers"
        title="Customers & 360° Profiles"
        subtitle="Active client accounts, contacts, services, projects, and billing"
        actions={
          <Button onClick={() => setShowCreate((v) => !v)}>
            <Plus className="w-4 h-4" aria-hidden="true" />
            {showCreate ? "Close Form" : "New Customer"}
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
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-4 gap-3">
              <Input placeholder="Customer name *" required value={name} onChange={(e) => setName(e.target.value)} />
              <Input placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
              <Input placeholder="Phone" value={phone} onChange={(e) => setPhone(e.target.value)} />
              <Input placeholder="GSTIN" value={gstin} onChange={(e) => setGstin(e.target.value)} />
              <div className="md:col-span-4 flex justify-end">
                <Button type="submit" variant="accent">Save Customer</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </AnimatedCollapse>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4 items-start">
        <Card className="xl:col-span-4 overflow-hidden">
          <div className="p-3 border-b border-[#E2E8F0]">
            <Input
              type="search"
              placeholder="Search customers..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="bg-[#F8FAFC]"
            />
          </div>
          <div className="divide-y divide-[#E2E8F0]">
            {loading ? (
              <div className="p-3.5 space-y-3">
                {Array.from({ length: 6 }).map((_, i) => (
                  <div key={i} className="space-y-1.5">
                    <Skeleton className="h-3.5 w-36" />
                    <Skeleton className="h-3 w-24" />
                  </div>
                ))}
              </div>
            ) : customers.length === 0 ? (
              <div className="p-4 text-xs text-[#475569]">No customers found.</div>
            ) : (
              customers.map((c) => (
                <button
                  key={c.id}
                  type="button"
                  onClick={() => void openCustomer360(c.id)}
                  className={`w-full text-left p-3.5 transition-colors cursor-pointer ${selected?.id === c.id ? "bg-[#F1F5F9]" : "hover:bg-[#F1F5F9]/60"
                    }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-sm text-[#0F172A]">{c.name}</span>
                    <Badge tone="success">{c.status}</Badge>
                  </div>
                  <div className="text-xs text-[#475569] mt-0.5 font-mono-num">
                    {c.gstin ? `GSTIN: ${c.gstin}` : c.email || c.phone || "—"}
                  </div>
                </button>
              ))
            )}
          </div>
        </Card>

        <Card className="xl:col-span-8 overflow-hidden">
          {!selected ? (
            <CardContent className="text-xs text-[#475569] py-10 text-center">
              Select a customer from the directory to view their 360° profile.
            </CardContent>
          ) : (
            <>
              <div className="p-5 border-b border-[#E2E8F0] flex flex-wrap items-center justify-between gap-3">
                <div>
                  <span className="font-mono-num text-xs text-[#475569]">{selected.status} Account</span>
                  <h2 className="font-headline text-lg font-semibold text-[#0F172A]">{selected.name}</h2>
                  <p className="text-xs text-[#475569]">
                    {selected.gstin ? `GSTIN: ${selected.gstin} • ` : ""}{selected.email || "No email"}
                  </p>
                </div>
              </div>

              <div className="px-5 border-b border-[#E2E8F0] flex items-center gap-5 overflow-x-auto bg-[#F1F5F9]">
                {[
                  { key: "overview", label: "Overview" },
                  { key: "contacts", label: `Contacts (${selected.contacts.length})` },
                  { key: "services", label: `Services (${selected.services.length})` },
                  { key: "projects", label: `Projects (${selected.projects.length})` },
                  { key: "invoices", label: `Invoices (${selected.invoices.length})` },
                ].map((t) => (
                  <button
                    key={t.key}
                    type="button"
                    onClick={() => setActiveTab(t.key as typeof activeTab)}
                    className={`py-2.5 border-b-2 text-xs font-semibold whitespace-nowrap cursor-pointer ${activeTab === t.key
                      ? "border-[#0F172A] text-[#0F172A]"
                      : "border-transparent text-[#475569] hover:text-[#0F172A]"
                      }`}
                  >
                    {t.label}
                  </button>
                ))}
              </div>

              <CardContent className="space-y-4">
                {detailLoading ? (
                  <div className="space-y-3">
                    <Skeleton className="h-16 w-full" />
                    <Skeleton className="h-12 w-full" />
                  </div>
                ) : (
                  <AnimatedTabContent tabKey={activeTab}>
                    {activeTab === "overview" && (
                      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                        <div className="p-3.5 rounded-[4px] border border-[#E2E8F0] bg-[#F8FAFC]">
                          <p className="text-xs text-[#475569]">Total Invoiced</p>
                          <p className="font-headline text-lg font-semibold font-mono-num">₹{totalInvoiced.toFixed(2)}</p>
                        </div>
                        <div className="p-3.5 rounded-[4px] border border-[#E2E8F0] bg-[#F8FAFC]">
                          <p className="text-xs text-[#475569]">Collected</p>
                          <p className="font-headline text-lg font-semibold text-[#15803D] font-mono-num">₹{totalCollected.toFixed(2)}</p>
                        </div>
                        <div className="p-3.5 rounded-[4px] border border-[#E2E8F0] bg-[#F8FAFC]">
                          <p className="text-xs text-[#475569]">Outstanding</p>
                          <p className="font-headline text-lg font-semibold text-[#B91C1C] font-mono-num">₹{totalOutstanding.toFixed(2)}</p>
                        </div>
                      </div>
                    )}

                    {activeTab === "contacts" && (
                      <div className="divide-y divide-[#E2E8F0] text-xs">
                        {selected.contacts.length === 0 ? "No contacts." : selected.contacts.map((ct) => (
                          <div key={ct.id} className="py-2 flex justify-between">
                            <span className="font-semibold text-[#0F172A]">{ct.firstName} {ct.lastName}</span>
                            <span className="text-[#475569]">{ct.email} · {ct.phone}</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {activeTab === "services" && (
                      <div className="divide-y divide-[#E2E8F0] text-xs">
                        {selected.services.length === 0 ? "No services." : selected.services.map((s) => (
                          <div key={s.id} className="py-2 flex justify-between">
                            <span className="font-semibold text-[#0F172A]">{s.name}</span>
                            <span className="font-mono-num">₹{s.agreedPrice} ({s.status})</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {activeTab === "projects" && (
                      <div className="divide-y divide-[#E2E8F0] text-xs">
                        {selected.projects.length === 0 ? "No projects." : selected.projects.map((p) => (
                          <div key={p.id} className="py-2 flex justify-between">
                            <span className="font-semibold text-[#0F172A]">{p.name}</span>
                            <Badge tone="accent">{p.status}</Badge>
                          </div>
                        ))}
                      </div>
                    )}

                    {activeTab === "invoices" && (
                      <div className="divide-y divide-[#E2E8F0] text-xs">
                        {selected.invoices.length === 0 ? "No invoices." : selected.invoices.map((inv) => (
                          <div key={inv.id} className="py-2 flex justify-between">
                            <span className="font-mono-num font-semibold text-[#0F172A]">{inv.invoiceNumber}</span>
                            <span className="font-mono-num">₹{inv.totalAmount} (Bal: ₹{inv.balanceDue})</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </AnimatedTabContent>
                )}
              </CardContent>
            </>
          )}
        </Card>
      </div>
    </div>
  );
}
