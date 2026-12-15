import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { TableRowsSkeleton } from "@/components/ui/skeleton";

interface EmployeeItem {
  id: string;
  employee_code: string;
  first_name: string;
  last_name: string;
  email: string;
  department_name: string | null;
  designation: string;
  employment_status: string;
  user: string | null;
}

export function EmployeesPage() {
  const [employees, setEmployees] = useState<EmployeeItem[]>([]);
  const [code, setCode] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [designation, setDesignation] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadEmployees() {
    setLoading(true);
    try {
      const res = await apiRequest<{ results: EmployeeItem[] }>("/employees/");
      setEmployees(res.results ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load employees");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadEmployees();
  }, []);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    try {
      await apiRequest("/employees/", {
        method: "POST",
        body: JSON.stringify({
          employee_code: code,
          first_name: firstName,
          last_name: lastName,
          email,
          designation,
        }),
      });
      setCode("");
      setFirstName("");
      setLastName("");
      setEmail("");
      setDesignation("");
      await loadEmployees();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create employee");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Employees"
        title="Employees Directory & HR"
        subtitle="Employee records, departments, and status (never auto-creates login accounts)"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <Card>
        <CardContent>
          <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-5 gap-2">
            <Input placeholder="Code (e.g. EMP-001) *" required value={code} onChange={(e) => setCode(e.target.value)} />
            <Input placeholder="First name *" required value={firstName} onChange={(e) => setFirstName(e.target.value)} />
            <Input placeholder="Last name" value={lastName} onChange={(e) => setLastName(e.target.value)} />
            <Input placeholder="Email *" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
            <div className="flex gap-2">
              <Input placeholder="Designation" value={designation} onChange={(e) => setDesignation(e.target.value)} />
              <Button type="submit" variant="accent">Add</Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
              <tr>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Employee</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Department / Designation</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">User Account</th>
                <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
              {loading ? (
                <TableRowsSkeleton rows={5} cols={4} />
              ) : employees.length === 0 ? (
                <tr><td colSpan={4} className="px-4 py-6 text-center text-xs text-[#475569]">No employees recorded.</td></tr>
              ) : (
                employees.map((emp) => (
                  <tr key={emp.id} className="hover:bg-[#F1F5F9]">
                    <td className="px-4 py-2.5">
                      <p className="font-semibold text-[#0F172A]">{emp.first_name} {emp.last_name}</p>
                      <p className="font-mono-num text-xs text-[#475569]">{emp.employee_code} • {emp.email}</p>
                    </td>
                    <td className="px-4 py-2.5 text-[#334155]">
                      {emp.department_name || "Unassigned"} • {emp.designation || "—"}
                    </td>
                    <td className="px-4 py-2.5">
                      <Badge tone={emp.user ? "success" : "neutral"}>
                        {emp.user ? "Linked" : "Not Linked"}
                      </Badge>
                    </td>
                    <td className="px-4 py-2.5">
                      <Badge tone={emp.employment_status === "ACTIVE" ? "success" : "warning"}>
                        {emp.employment_status}
                      </Badge>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
