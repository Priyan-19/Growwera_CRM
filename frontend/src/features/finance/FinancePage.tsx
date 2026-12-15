import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton, TableRowsSkeleton } from "@/components/ui/skeleton";

interface InvoiceItem {
  id: string;
  invoice_number: string;
  customer: string;
  customer_name: string;
  status: string;
  due_date: string | null;
  total_amount: string;
  amount_paid: string;
  balance_due: string;
}

interface PaymentItem {
  id: string;
  payment_number: string;
  customer_name: string;
  amount: string;
  allocated_amount: string;
  payment_date: string;
  payment_method: string;
}

interface CustomerOption {
  id: string;
  name: string;
}

export function FinancePage() {
  const [invoices, setInvoices] = useState<InvoiceItem[]>([]);
  const [payments, setPayments] = useState<PaymentItem[]>([]);
  const [customers, setCustomers] = useState<CustomerOption[]>([]);
  const [customerId, setCustomerId] = useState("");
  const [desc, setDesc] = useState("");
  const [unitPrice, setUnitPrice] = useState("");
  const [taxRate, setTaxRate] = useState("18.00");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAll() {
    setLoading(true);
    try {
      const [iRes, pRes, cRes] = await Promise.all([
        apiRequest<{ results: InvoiceItem[] }>("/finance/invoices/"),
        apiRequest<{ results: PaymentItem[] }>("/finance/payments/"),
        apiRequest<{ results: CustomerOption[] }>("/customers/"),
      ]);
      setInvoices(iRes.results ?? []);
      setPayments(pRes.results ?? []);
      setCustomers(cRes.results ?? []);
      if (cRes.results?.length && !customerId) setCustomerId(cRes.results[0].id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load finance data");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function handleCreateInvoice(e: FormEvent) {
    e.preventDefault();
    try {
      await apiRequest("/finance/invoices/", {
        method: "POST",
        body: JSON.stringify({
          customer: customerId,
          items_input: [
            {
              description: desc,
              quantity: "1.00",
              unit_price: unitPrice,
              tax_rate_snapshot: taxRate || "0.00",
            },
          ],
        }),
      });
      setDesc("");
      setUnitPrice("");
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create invoice");
    }
  }

  async function issueInvoice(id: string) {
    await apiRequest(`/finance/invoices/${id}/issue/`, { method: "POST" });
    await loadAll();
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Finance"
        title="Finance, Invoices & Payments"
        subtitle="NUMERIC(12,2) precision invoicing, partial payments, and allocations"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <Card>
        <CardContent>
          <form onSubmit={handleCreateInvoice} className="grid grid-cols-1 md:grid-cols-5 gap-2">
            <select
              aria-label="Customer"
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              className="border border-[#E2E8F0] rounded-[4px] px-2 py-1.5 text-xs bg-[#FFFFFF]"
            >
              {customers.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <Input placeholder="Line item description *" required value={desc} onChange={(e) => setDesc(e.target.value)} />
            <Input placeholder="Unit price (INR) *" type="number" step="0.01" required value={unitPrice} onChange={(e) => setUnitPrice(e.target.value)} />
            <Input placeholder="GST %" type="number" step="0.01" value={taxRate} onChange={(e) => setTaxRate(e.target.value)} />
            <Button type="submit" variant="accent" disabled={!customerId}>Create Draft Invoice</Button>
          </form>
        </CardContent>
      </Card>

      <Card className="overflow-hidden">
        <div className="p-4 border-b border-[#E2E8F0] flex items-center justify-between">
          <h2 className="text-[15px] font-semibold text-[#0F172A]">Invoices ({invoices.length})</h2>
          <span className="font-mono-num text-xs text-[#475569]">NUMERIC(12,2) Precision</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
              <tr>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Invoice #</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Customer</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Invoiced</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Allocated</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Balance</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Status</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
              {loading ? (
                <TableRowsSkeleton rows={5} cols={7} />
              ) : invoices.length === 0 ? (
                <tr><td colSpan={7} className="px-4 py-6 text-center text-xs text-[#475569]">No invoices yet.</td></tr>
              ) : (
                invoices.map((inv) => (
                  <tr key={inv.id} className="hover:bg-[#F1F5F9]">
                    <td className="px-4 py-2.5 font-mono-num text-xs">{inv.invoice_number}</td>
                    <td className="px-4 py-2.5 font-semibold text-[#0F172A]">{inv.customer_name}</td>
                    <td className="px-4 py-2.5 text-right font-mono-num">₹{inv.total_amount}</td>
                    <td className="px-4 py-2.5 text-right font-mono-num">₹{inv.amount_paid}</td>
                    <td className="px-4 py-2.5 text-right font-mono-num font-semibold text-[#B91C1C]">₹{inv.balance_due}</td>
                    <td className="px-4 py-2.5">
                      <Badge tone={inv.status === "PAID" ? "success" : inv.status === "OVERDUE" ? "destructive" : "warning"}>
                        {inv.status}
                      </Badge>
                    </td>
                    <td className="px-4 py-2.5 text-right">
                      {inv.status === "DRAFT" && (
                        <Button size="sm" variant="accent" onClick={() => void issueInvoice(inv.id)}>Issue</Button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </Card>

      <Card className="overflow-hidden">
        <div className="p-4 border-b border-[#E2E8F0]">
          <h2 className="text-[15px] font-semibold text-[#0F172A]">Payment Receipts ({payments.length})</h2>
        </div>
        <div className="divide-y divide-[#E2E8F0]">
          {loading ? (
            <div className="p-4 space-y-3">
              {Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="flex justify-between items-center">
                  <div className="space-y-1.5">
                    <Skeleton className="h-3.5 w-44" />
                    <Skeleton className="h-3 w-28" />
                  </div>
                  <Skeleton className="h-4 w-20" />
                </div>
              ))}
            </div>
          ) : payments.length === 0 ? (
            <div className="p-4 text-xs text-[#475569]">No payments recorded.</div>
          ) : (
            payments.map((p) => (
              <div key={p.id} className="px-4 py-3 flex items-center justify-between text-xs">
                <div>
                  <div className="font-semibold text-[#0F172A] font-mono-num">{p.payment_number} — {p.customer_name}</div>
                  <div className="text-[#475569]">{p.payment_date} · {p.payment_method}</div>
                </div>
                <div className="text-right font-mono-num">
                  <div className="font-semibold text-[#0F172A]">₹{p.amount}</div>
                  <div className="text-[11px] text-[#475569]">Allocated: ₹{p.allocated_amount}</div>
                </div>
              </div>
            ))
          )}
        </div>
      </Card>
    </div>
  );
}
