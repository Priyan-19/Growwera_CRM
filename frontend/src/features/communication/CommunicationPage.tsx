import { useEffect, useState, type FormEvent } from "react";
import { apiDownload, apiRequest } from "@/api/client";
import { formatLabel } from "@/utils/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

interface ActivityItem {
  id: string;
  activity_type: string;
  subject: string;
  activity_at: string;
}

interface DocumentItem {
  id: string;
  file_name: string;
  mime_type: string;
  file_size: number;
}

export function CommunicationPage() {
  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [subject, setSubject] = useState("");
  const [activityType, setActivityType] = useState("CALL");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAll() {
    setLoading(true);
    try {
      const [aRes, dRes] = await Promise.all([
        apiRequest<{ results: ActivityItem[] }>("/communication/activities/"),
        apiRequest<{ results: DocumentItem[] }>("/documents/"),
      ]);
      setActivities(aRes.results ?? []);
      setDocuments(dRes.results ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load communication data");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function handleLogActivity(e: FormEvent) {
    e.preventDefault();
    await apiRequest("/communication/activities/", {
      method: "POST",
      body: JSON.stringify({ activity_type: activityType, subject }),
    });
    setSubject("");
    await loadAll();
  }

  async function handleFileUpload(file: File | null) {
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    await apiRequest("/documents/", { method: "POST", body: form });
    await loadAll();
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Communication"
        title="Communication & Documents"
        subtitle="Activity log, support tickets, and authorized S3/SeaweedFS document storage"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4 items-start">
        <Card className="xl:col-span-6">
          <CardContent className="space-y-3">
            <div className="text-[15px] font-semibold text-[#0F172A]">Log Activity</div>
            <form onSubmit={handleLogActivity} className="flex flex-col sm:flex-row gap-2">
              <select
                aria-label="Activity type"
                value={activityType}
                onChange={(e) => setActivityType(e.target.value)}
                className="border border-[#E2E8F0] rounded-[4px] px-2 py-1.5 text-xs bg-[#FFFFFF] w-full sm:w-auto"
              >
                <option value="CALL">Call</option>
                <option value="EMAIL">Email</option>
                <option value="MEETING">Meeting</option>
                <option value="NOTE">Note</option>
                <option value="FOLLOW_UP">Follow Up</option>
              </select>
              <Input placeholder="Activity summary *" required value={subject} onChange={(e) => setSubject(e.target.value)} />
              <Button type="submit" variant="accent" className="w-full sm:w-auto">Log</Button>
            </form>
            <div className="divide-y divide-[#E2E8F0] pt-2">
              {loading ? (
                <div className="py-2 space-y-3">
                  {Array.from({ length: 4 }).map((_, i) => (
                    <div key={i} className="flex justify-between items-center">
                      <Skeleton className="h-3.5 w-48" />
                      <Skeleton className="h-5 w-14 rounded-full" />
                    </div>
                  ))}
                </div>
              ) : activities.length === 0 ? (
                <div className="text-xs text-[#475569] py-3">No activities logged yet.</div>
              ) : (
                activities.map((a) => (
                  <div key={a.id} className="py-2.5 flex items-center justify-between text-xs">
                    <span className="font-medium text-[#0F172A]">{a.subject}</span>
                    <Badge>{formatLabel(a.activity_type)}</Badge>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>

        <Card className="xl:col-span-6">
          <CardContent className="space-y-3">
            <div className="text-[15px] font-semibold text-[#0F172A]">Documents ({documents.length})</div>
            <input
              type="file"
              aria-label="Upload document"
              onChange={(e) => void handleFileUpload(e.target.files?.[0] ?? null)}
              className="text-xs"
            />
            <div className="divide-y divide-[#E2E8F0]">
              {loading ? (
                <div className="py-2 space-y-3">
                  {Array.from({ length: 4 }).map((_, i) => (
                    <div key={i} className="flex justify-between items-center">
                      <div className="space-y-1.5">
                        <Skeleton className="h-3.5 w-40" />
                        <Skeleton className="h-3 w-20" />
                      </div>
                      <Skeleton className="h-7 w-20" />
                    </div>
                  ))}
                </div>
              ) : documents.length === 0 ? (
                <div className="text-xs text-[#475569] py-3">No documents uploaded.</div>
              ) : (
                documents.map((d) => (
                  <div key={d.id} className="py-2.5 flex items-center justify-between text-xs">
                    <div>
                      <div className="font-semibold text-[#0F172A]">{d.file_name}</div>
                      <div className="font-mono-num text-[#475569]">{d.file_size} bytes</div>
                    </div>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => void apiDownload(`/documents/${d.id}/download/`, d.file_name)}
                    >
                      Download
                    </Button>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
