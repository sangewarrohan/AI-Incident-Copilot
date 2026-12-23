"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { apiFetch } from "@/lib/api/client";

export default function IncidentDetail() {
  const params = useParams();
  const id = params?.id as string;
  const [incident, setIncident] = useState<{id: string; title: string; status: string; severity?: string; summary?: string; alerts?: {id: string; metric: string; severity: string}[]} | null>(null);

  useEffect(() => {
    if (id) apiFetch(`/api/v1/incidents/${id}`).then(setIncident).catch(console.error);
  }, [id]);

  if (!incident) return <div className="p-8">Loading...</div>;

  return (
    <div className="min-h-screen bg-[var(--bg)] text-[var(--text)] p-8">
      <div className="max-w-4xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">{incident.title}</h1>
        <div className="p-4 bg-white border border-[var(--border)] rounded-lg">
          <p className="text-sm text-muted-foreground mb-2">Status: {incident.status} · Severity: {incident.severity}</p>
          {incident.summary && <p className="text-text">{incident.summary}</p>}
        </div>
        <section>
          <h2 className="text-lg font-semibold mb-2">Alerts</h2>
          <div className="space-y-2">
            {incident.alerts?.map((a) => (
              <div key={a.id} className="p-3 bg-white border border-[var(--border)] rounded-md">
                {a.metric} — {a.severity}
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
