import { notFound } from "next/navigation";
import { Card, CardHeader, CardBody } from "@/components/ui/Card";
import { Pill } from "@/components/ui/Pill";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

async function fetchWorkflow(id: string) {
  try {
    const res = await fetch(`${API_BASE}/workflows/${id}`, { cache: "no-store" });
    if (res.status === 404) return null;
    if (!res.ok) throw new Error("Failed to fetch workflow");
    return res.json();
  } catch (error) {
    return null;
  }
}

export default async function WorkflowDetail({ params }: { params: { id: string } }) {
  const wf = await fetchWorkflow(params.id);
  if (!wf) notFound();

  return (
    <div className="space-y-6">
      <section className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="space-y-2">
          <h1 className="font-display text-2xl md:text-3xl">{wf.workflow.name}</h1>
          <p className="text-sm text-specwerkBlack/70">{wf.workflow.description}</p>
        </div>
        <div className="flex items-center gap-2">
          <Pill tone="default">Active</Pill>
          {wf.workflow.schedule && (
            <Pill tone="default">Scheduled</Pill>
          )}
        </div>
      </section>

      <Card>
        <CardHeader
          title="Steps"
          subtitle={`${wf.workflow.steps.length} steps in execution order`}
        />
        <CardBody>
          <ol className="space-y-3">
            {wf.workflow.steps.map((step: any, idx: number) => (
              <li key={step.id} className="border border-specwerkLine/70 rounded-panel px-3 py-3 bg-white">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0 w-6 h-6 rounded-full bg-specwerkBlack/10 flex items-center justify-center text-[10px] font-mono text-specwerkBlack/70">
                      {idx + 1}
                    </div>
                    <div className="space-y-1">
                      <div className="font-display text-sm tracking-wide">{step.id}</div>
                      <div className="flex items-center gap-2">
                        <Pill tone="default">{step.type}</Pill>
                        {step.type === "tool" && (
                          <span className="text-xs text-specwerkBlack/60 font-mono">
                            {step.tool}
                          </span>
                        )}
                        {step.type === "code" && (
                          <span className="text-xs text-specwerkBlack/60 font-mono">
                            {step.function}
                          </span>
                        )}
                        {step.type === "agent" && (
                          <span className="text-xs text-specwerkBlack/60">
                            {step.agent}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </li>
            ))}
          </ol>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title="Raw Spec" />
        <CardBody>
          <pre className="text-xs bg-black/90 text-white p-3 overflow-x-auto rounded-md font-mono">
            {JSON.stringify(wf, null, 2)}
          </pre>
        </CardBody>
      </Card>
    </div>
  );
}
