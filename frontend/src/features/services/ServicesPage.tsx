import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { TableRowsSkeleton } from "@/components/ui/skeleton";
import { AnimatedTabContent } from "@/components/MotionPrimitives";

interface ServiceCategory {
  id: string;
  name: string;
}

interface ServiceItem {
  id: string;
  name: string;
  category_name: string;
  default_price: string;
  billing_type: string;
  is_active: boolean;
}

interface CustomerServiceItem {
  id: string;
  service_name_snapshot: string;
  agreed_price: string;
  billing_type: string;
  status: string;
}

export function ServicesPage() {
  const [tab, setTab] = useState<"catalog" | "purchased">("catalog");
  const [categories, setCategories] = useState<ServiceCategory[]>([]);
  const [services, setServices] = useState<ServiceItem[]>([]);
  const [customerServices, setCustomerServices] = useState<CustomerServiceItem[]>([]);
  const [catName, setCatName] = useState("");
  const [svcName, setSvcName] = useState("");
  const [svcCat, setSvcCat] = useState("");
  const [svcPrice, setSvcPrice] = useState("");
  const [billingType, setBillingType] = useState("ONE_TIME");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAll() {
    setLoading(true);
    try {
      const [cRes, sRes, csRes] = await Promise.all([
        apiRequest<ServiceCategory[]>("/services/categories/"),
        apiRequest<{ results: ServiceItem[] }>("/services/"),
        apiRequest<{ results: CustomerServiceItem[] }>("/services/customer-services/"),
      ]);
      setCategories(cRes ?? []);
      if (cRes?.length && !svcCat) setSvcCat(cRes[0].id);
      setServices(sRes.results ?? []);
      setCustomerServices(csRes.results ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load services");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function handleAddCategory(e: FormEvent) {
    e.preventDefault();
    await apiRequest("/services/categories/", { method: "POST", body: JSON.stringify({ name: catName }) });
    setCatName("");
    await loadAll();
  }

  async function handleAddService(e: FormEvent) {
    e.preventDefault();
    await apiRequest("/services/", {
      method: "POST",
      body: JSON.stringify({
        category: svcCat,
        name: svcName,
        default_price: svcPrice || "0.00",
        billing_type: billingType,
      }),
    });
    setSvcName("");
    setSvcPrice("");
    await loadAll();
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Services"
        title="Services Catalog & Subscriptions"
        subtitle="Manage reusable agency offerings separately from purchased customer services"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <CardContent className="space-y-3">
            <div className="text-sm font-semibold text-[#0F172A]">Add Category</div>
            <form onSubmit={handleAddCategory} className="flex gap-2">
              <Input placeholder="Category name *" required value={catName} onChange={(e) => setCatName(e.target.value)} />
              <Button type="submit">Add</Button>
            </form>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="space-y-3">
            <div className="text-sm font-semibold text-[#0F172A]">Add Catalog Service</div>
            <form onSubmit={handleAddService} className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <select
                aria-label="Category"
                value={svcCat}
                onChange={(e) => setSvcCat(e.target.value)}
                className="border border-[#E2E8F0] rounded-[4px] px-2 py-1.5 text-xs bg-[#FFFFFF]"
              >
                {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              <Input placeholder="Service name *" required value={svcName} onChange={(e) => setSvcName(e.target.value)} />
              <Input placeholder="Default price (INR)" type="number" step="0.01" required value={svcPrice} onChange={(e) => setSvcPrice(e.target.value)} />
              <select
                aria-label="Billing type"
                value={billingType}
                onChange={(e) => setBillingType(e.target.value)}
                className="border border-[#E2E8F0] rounded-[4px] px-2 py-1.5 text-xs bg-[#FFFFFF]"
              >
                <option value="ONE_TIME">One-time</option>
                <option value="MONTHLY">Monthly</option>
                <option value="QUARTERLY">Quarterly</option>
                <option value="ANNUAL">Annual</option>
              </select>
              <div className="sm:col-span-2 flex justify-end"><Button type="submit" variant="accent" className="w-full sm:w-auto">Save Service</Button></div>
            </form>
          </CardContent>
        </Card>
      </div>

      <div className="border-b border-[#E2E8F0] flex items-center gap-6 overflow-x-auto no-scrollbar">
        <button
          type="button"
          onClick={() => setTab("catalog")}
          className={`py-2.5 border-b-2 text-xs font-semibold whitespace-nowrap cursor-pointer ${
            tab === "catalog" ? "border-[#0F172A] text-[#0F172A]" : "border-transparent text-[#475569]"
          }`}
        >
          Service Catalog ({services.length})
        </button>
        <button
          type="button"
          onClick={() => setTab("purchased")}
          className={`py-2.5 border-b-2 text-xs font-semibold whitespace-nowrap cursor-pointer ${
            tab === "purchased" ? "border-[#0F172A] text-[#0F172A]" : "border-transparent text-[#475569]"
          }`}
        >
          Purchased Customer Services ({customerServices.length})
        </button>
      </div>

      <AnimatedTabContent tabKey={tab}>
      <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
              <tr>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Service</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Billing Type</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Price</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
              {loading ? (
                <TableRowsSkeleton rows={5} cols={4} />
              ) : tab === "catalog"
                ? services.map((s) => (
                    <tr key={s.id} className="hover:bg-[#F1F5F9]">
                      <td className="px-4 py-2.5">
                        <div className="font-semibold text-[#0F172A]">{s.name}</div>
                        <div className="text-xs text-[#475569]">{s.category_name}</div>
                      </td>
                      <td className="px-4 py-2.5">{formatLabel(s.billing_type)}</td>
                      <td className="px-4 py-2.5 text-right font-mono-num">₹{s.default_price}</td>
                      <td className="px-4 py-2.5"><Badge tone="success">{s.is_active ? "Active" : "Inactive"}</Badge></td>
                    </tr>
                  ))
                : customerServices.map((cs) => (
                    <tr key={cs.id} className="hover:bg-[#F1F5F9]">
                      <td className="px-4 py-2.5 font-semibold text-[#0F172A]">{cs.service_name_snapshot}</td>
                      <td className="px-4 py-2.5">{formatLabel(cs.billing_type)}</td>
                      <td className="px-4 py-2.5 text-right font-mono-num">₹{cs.agreed_price}</td>
                      <td className="px-4 py-2.5"><Badge tone={cs.status === "ACTIVE" ? "success" : "neutral"}>{formatLabel(cs.status)}</Badge></td>
                    </tr>
                  ))}
            </tbody>
          </table>
        </div>
      </Card>
      </AnimatedTabContent>
    </div>
  );
}
