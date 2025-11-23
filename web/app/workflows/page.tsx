import Link from "next/link";
import { Card, CardHeader, CardBody } from "@/components/ui/Card";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

async function fetchWorkflows() {
  try {
    const res = await fetch(`${API_BASE}/workflows`, { cache: "no-store" });
    if (!res.ok) return [];
    return res.json();
  } catch (error) {
    return [];
  }
}

export default async function WorkflowsPage() {
  const workflows = await fetchWorkflows();

  return (
    <div className="space-y-6">
      <section>
        <h1 className="font-display text-2xl md:text-3xl mb-2">Workflows</h1>
        <p className="text-sm text-specwerkBlack/70">
          All workflow specs detected in the runtime.
        </p>
      </section>

      <Card>
        <CardHeader title="Workflow Registry" />
        <CardBody>
          {workflows.length === 0 && (
            <div className="text-sm text-specwerkBlack/60">
              No workflows configured. Add spec files under{" "}
              <code className="font-mono text-xs">specs/</code> and restart the server.
            </div>
          )}
          {workflows.length > 0 && (
            <div className="space-y-2">
              {workflows.map((wf: any) => (
                <Link
                  key={wf.id}
                  href={`/workflows/${wf.id}`}
                  className="block border border-specwerkLine/70 rounded-panel px-3 py-3 bg-white hover:border-specwerkRed transition-colors"
                >
                  <div className="flex items-center justify-between gap-2">
                    <div className="space-y-1">
                      <div className="font-display text-sm tracking-wide text-specwerkRed">
                        {wf.id}
                      </div>
                      <p className="text-xs text-specwerkBlack/70">{wf.description}</p>
                    </div>
                    <span className="text-[11px] uppercase tracking-[0.18em] text-specwerkBlack/40 hover:text-specwerkRed">
                      →
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </CardBody>
      </Card>
    </div>
  );
}
