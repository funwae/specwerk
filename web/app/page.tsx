import Link from "next/link";
import { Card, CardHeader, CardBody } from "@/components/ui/Card";
import { Metric } from "@/components/ui/Metric";
import { Pill } from "@/components/ui/Pill";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

async function fetchWorkflows() {
  try {
    const res = await fetch(`${API_BASE}/workflows`, { cache: "no-store" });
    if (!res.ok) return [];
    return res.json();
  } catch {
    return [];
  }
}

export default async function DashboardPage() {
  const workflows = await fetchWorkflows();

  return (
    <div className="space-y-6">
      <section className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="space-y-2">
          <h1 className="font-display text-3xl md:text-4xl leading-tight">
            SpecWerk Studio
          </h1>
          <p className="text-sm text-specwerkBlack/70 max-w-xl">
            Spec-first AI automation control room. Define workflows as specs, run
            deterministic tools, and let a thin agent layer narrate the results.
          </p>
        </div>
        <div className="flex flex-col items-end gap-2 text-right text-[11px] text-specwerkBlack/60">
          <Pill tone="ok">Demo Online</Pill>
          <span className="font-mono">
            API: <span className="text-specwerkBlack/80">{API_BASE}</span>
          </span>
        </div>
      </section>

      <section className="grid md:grid-cols-3 gap-4">
        <Card className="md:col-span-2">
          <CardHeader
            title="Workflows"
            subtitle="Specs detected in the runtime. Click a workflow to inspect steps and run."
            aside={
              <Link
                href="/workflows"
                className="text-[11px] uppercase tracking-[0.18em] text-specwerkRed hover:text-specwerkBlack"
              >
                View all →
              </Link>
            }
          />
          <CardBody>
            {workflows.length === 0 && (
              <div className="text-sm text-specwerkBlack/60">
                No workflows found. Add spec files under{" "}
                <code className="font-mono text-xs">specs/</code> and restart
                the server.
              </div>
            )}
            {workflows.length > 0 && (
              <div className="grid md:grid-cols-2 gap-3">
                {workflows.map((wf: any) => (
                  <Link
                    key={wf.id}
                    href={`/workflows/${wf.id}`}
                    className="group border border-specwerkLine/70 rounded-panel px-3 py-3 bg-white hover:border-specwerkRed transition-colors"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="space-y-1">
                        <div className="font-display text-sm tracking-wide">
                          {wf.id}
                        </div>
                        <p className="text-xs text-specwerkBlack/70 line-clamp-2">
                          {wf.description}
                        </p>
                      </div>
                      <span className="text-[11px] uppercase tracking-[0.18em] text-specwerkBlack/40 group-hover:text-specwerkRed">
                        Inspect
                      </span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </CardBody>
        </Card>

        <Card>
          <CardHeader
            title="Studio Demo"
            subtitle="Upload a spec and run it live with DeepSeek."
          />
          <CardBody>
            <div className="space-y-3">
              <p className="text-sm text-specwerkBlack/75">
                Try the public SpecWerk demo: upload a small spec, fill in the
                fields, and watch the workflow execute step by step.
              </p>
              <Link
                href="/studio"
                className="inline-flex items-center justify-center px-3 py-2 bg-specwerkRed text-white text-[11px] font-semibold uppercase tracking-[0.18em] hover:bg-specwerkBlack transition"
              >
                Launch Studio Demo
              </Link>
              <div className="border-t border-specwerkLine/60 pt-3 mt-2 space-y-1 text-[11px] text-specwerkBlack/70">
                <div className="font-mono">
                  spec: <span className="text-specwerkBlack/90">invoice-recon-demo.yaml</span>
                </div>
                <div>Tools: demo.fetch_invoices · demo.fetch_payments · demo.match_invoices</div>
              </div>
            </div>
          </CardBody>
        </Card>
      </section>
    </div>
  );
}
