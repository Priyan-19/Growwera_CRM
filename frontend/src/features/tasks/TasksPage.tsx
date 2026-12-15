import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CardGridSkeleton, TableRowsSkeleton } from "@/components/ui/skeleton";
import { AnimatedTabContent } from "@/components/MotionPrimitives";

interface TaskItem {
  id: string;
  title: string;
  priority: string;
  status: string;
  due_date: string | null;
}

const TASK_STATUSES = ["TODO", "IN_PROGRESS", "IN_REVIEW", "BLOCKED", "DONE"];

export function TasksPage() {
  const [tasks, setTasks] = useState<TaskItem[]>([]);
  const [view, setView] = useState<"list" | "kanban">("list");
  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState("MEDIUM");
  const [dueDate, setDueDate] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadTasks() {
    setLoading(true);
    try {
      const res = await apiRequest<{ results: TaskItem[] }>("/tasks/");
      setTasks(res.results ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load tasks");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadTasks();
  }, []);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    await apiRequest("/tasks/", {
      method: "POST",
      body: JSON.stringify({ title, priority, due_date: dueDate || null }),
    });
    setTitle("");
    setDueDate("");
    await loadTasks();
  }

  async function updateStatus(id: string, status: string) {
    await apiRequest(`/tasks/${id}/`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    await loadTasks();
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Tasks"
        title="Unified Task Workspace"
        subtitle="Manage project tasks, follow-ups, finance reminders, and internal work"
        actions={
          <div className="flex gap-1.5">
            <Button variant={view === "list" ? "primary" : "outline"} size="sm" onClick={() => setView("list")}>
              List View
            </Button>
            <Button variant={view === "kanban" ? "primary" : "outline"} size="sm" onClick={() => setView("kanban")}>
              Kanban View
            </Button>
          </div>
        }
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <Card>
        <CardContent>
          <form onSubmit={handleCreate} className="flex flex-col sm:flex-row flex-wrap gap-3">
            <Input placeholder="Task title *" required value={title} onChange={(e) => setTitle(e.target.value)} className="w-full sm:max-w-xs" />
            <select
              aria-label="Priority"
              value={priority}
              onChange={(e) => setPriority(e.target.value)}
              className="w-full sm:w-auto border border-[#E2E8F0] rounded-[4px] px-3 py-1.5 text-[13px] bg-[#FFFFFF]"
            >
              <option value="LOW">LOW</option>
              <option value="MEDIUM">MEDIUM</option>
              <option value="HIGH">HIGH</option>
              <option value="URGENT">URGENT</option>
            </select>
            <Input type="date" aria-label="Due date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} className="w-full sm:max-w-[160px]" />
            <Button type="submit" variant="accent" className="w-full sm:w-auto">Add Task</Button>
          </form>
        </CardContent>
      </Card>

      <AnimatedTabContent tabKey={view}>
      {view === "list" ? (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead className="bg-[#F1F5F9] border-b border-[#E2E8F0]">
                <tr>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Task</th>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Priority</th>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase">Status</th>
                  <th className="px-4 py-2 text-xs font-semibold text-[#475569] uppercase text-right">Due Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0] text-[13px]">
                {loading ? (
                  <TableRowsSkeleton rows={5} cols={4} />
                ) : tasks.length === 0 ? (
                  <tr><td colSpan={4} className="px-4 py-6 text-center text-xs text-[#475569]">No tasks yet.</td></tr>
                ) : (
                  tasks.map((t) => (
                    <tr key={t.id} className="hover:bg-[#F1F5F9]">
                      <td className="px-4 py-2.5 font-semibold text-[#0F172A]">{t.title}</td>
                      <td className="px-4 py-2.5">
                        <Badge tone={t.priority === "URGENT" ? "destructive" : t.priority === "HIGH" ? "warning" : "neutral"}>
                          {t.priority}
                        </Badge>
                      </td>
                      <td className="px-4 py-2.5">
                        <select
                          aria-label={`Status for ${t.title}`}
                          value={t.status}
                          onChange={(e) => void updateStatus(t.id, e.target.value)}
                          className="border border-[#E2E8F0] rounded-[4px] px-2 py-1 text-xs bg-[#FFFFFF]"
                        >
                          {TASK_STATUSES.map((s) => <option key={s} value={s}>{formatLabel(s)}</option>)}
                        </select>
                      </td>
                      <td className="px-4 py-2.5 text-right font-mono-num text-xs text-[#475569]">
                        {t.due_date || "—"}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      ) : loading ? (
        <CardGridSkeleton count={5} columnsClass="grid-cols-1 md:grid-cols-5" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          {TASK_STATUSES.map((col) => (
            <Card key={col} className="overflow-hidden">
              <div className="px-3 py-2 border-b border-[#E2E8F0] text-xs font-semibold text-[#0F172A] bg-[#F1F5F9]">
                {col} ({tasks.filter((t) => t.status === col).length})
              </div>
              <div className="p-2 space-y-2">
                {tasks.filter((t) => t.status === col).map((t) => (
                  <div key={t.id} className="p-2.5 border border-[#E2E8F0] rounded-[4px] bg-[#FFFFFF] text-xs space-y-1">
                    <div className="font-semibold text-[#0F172A]">{t.title}</div>
                    <div className="text-[11px] font-mono-num text-[#475569]">{t.priority} · {t.due_date || "No due"}</div>
                  </div>
                ))}
              </div>
            </Card>
          ))}
        </div>
      )}
      </AnimatedTabContent>
    </div>
  );
}
