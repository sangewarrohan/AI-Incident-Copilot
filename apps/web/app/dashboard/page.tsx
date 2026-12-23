"use client";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api/client";
import { Button } from "@/components/ui/button";

export default function Dashboard() {
  const [services, setServices] = useState<{id: string; name: string; description?: string}[]>([]);
  const [incidents, setIncidents] = useState<{id: string; title: string; severity?: string; status?: string}[]>([]);
  const [alerts, setAlerts] = useState<{id: string; metric: string; severity: string; started_at: string}[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [s, i, a] = await Promise.all([
          apiFetch("/api/v1/services"),
          apiFetch("/api/v1/incidents"),
          apiFetch("/api/v1/alerts"),
        ]);
        setServices(s);
        setIncidents(i);
        setAlerts(a);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <div className="p-8">Loading...</div>;

  return (
    <div className="min-h-screen bg-[var(--bg)] text-[var(--text)] p-8">
      <div className="max-w-7xl mx-auto space-y-8">
        <header className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <Button variant="secondary" onClick={() => window.location.href = "/login"}>Sign out</Button>
        </header>

        <section>
          <h2 className="text-xl font-semibold mb-4">Services</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {services.map((s) => (
              <div key={s.id} className="p-4 bg-white border border-[var(--border)] rounded-lg shadow-sm">
                <h3 className="font-semibold">{s.name}</h3>
                <p className="text-sm text-muted-foreground">{s.description || "No description"}</p>
              </div>
            ))}
            {services.length === 0 && <p className="text-muted-foreground">No services registered.</p>}
          </div>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-4">Open Incidents</h2>
          <div className="space-y-2">
            {incidents.filter(i => i.status === "open").map((inc) => (
              <div key={inc.id} className="p-4 bg-white border border-[var(--border)] rounded-lg flex justify-between items-center">
                <div>
                  <h3 className="font-semibold">{inc.title}</h3>
                  <p className="text-sm text-muted-foreground">{inc.severity}</p>
                </div>
                <Button variant="ghost" size="compact" onClick={() => window.location.href = "/incidents/" + inc.id}>View</Button>
              </div>
            ))}
            {incidents.filter(i => i.status === "open").length === 0 && <p className="text-muted-foreground">No open incidents.</p>}
          </div>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-4">Recent Alerts</h2>
          <div className="space-y-2">
            {alerts.slice(0, 10).map((a) => (
              <div key={a.id} className="p-3 bg-white border border-[var(--border)] rounded-md flex justify-between items-center">
                <span className="text-sm">{a.metric}</span>
                <span className="text-xs text-muted-foreground">{new Date(a.started_at).toLocaleString()}</span>
              </div>
            ))}
            {alerts.length === 0 && <p className="text-muted-foreground">No alerts.</p>}
          </div>
        </section>
      </div>
    </div>
  );
}