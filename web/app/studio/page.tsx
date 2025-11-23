"use client";

import { useState } from "react";
import { Card, CardHeader, CardBody } from "@/components/ui/Card";
import { Pill } from "@/components/ui/Pill";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

type RunResult = {
  ok: boolean;
  date?: string;
  steps?: Record<string, any>;
  error?: string;
};

export default function StudioPage() {
  const [date, setDate] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<RunResult | null>(null);

  const runDemo = async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await fetch(`${API_BASE}/workflows/invoice_reconciliation/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ parameters: { date: date || undefined } }),
      });
      const json = await res.json();
      if (json.status === "success" || json.status === "error") {
        setResult({
          ok: json.status === "success",
          date: date || new Date().toISOString().slice(0, 10),
          steps: json.last_step_output,
          error: json.status === "error" ? json.last_step_output?.error : undefined,
        });
      } else {
        setResult({ ok: false, error: "Unexpected response format" });
      }
    } catch (e: any) {
      setResult({ ok: false, error: e?.message ?? "Request failed" });
    } finally {
      setLoading(false);
    }
  };

  const recon = result?.steps;
  const summary = result?.steps?.text;

  return (
    <div className="space-y-6">
      <section className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div className="space-y-2">
          <h1 className="font-display text-2xl md:text-3xl">
            SpecWerk Studio Demo
          </h1>
          <p className="text-sm text-specwerkBlack/70 max-w-xl">
            A live, scoped demo of SpecWerk: we run a single workflow—invoice
            reconciliation—using deterministic tools and a DeepSeek-powered
            agent for summarization.
          </p>
        </div>
        <div className="flex flex-col items-end gap-1 text-[11px] text-specwerkBlack/60">
          <Pill tone="ok">Live</Pill>
          <span className="font-mono">workflow: invoice_reconciliation</span>
        </div>
      </section>

      <Card>
        <CardHeader
          title="Run Workflow"
          subtitle="Set the date and run the invoice reconciliation workflow end-to-end."
        />
        <CardBody>
          <div className="flex flex-col md:flex-row md:items-end gap-4">
            <div>
              <label className="block text-xs uppercase tracking-[0.18em] text-specwerkBlack/60 mb-1">
                Date
              </label>
              <input
                type="date"
                value={date}
                onChange={(e) => setDate(e.target.value)}
                className="border border-specwerkLine/80 bg-white px-2 py-1 text-sm rounded-md"
              />
              <p className="mt-1 text-[11px] text-specwerkBlack/60">
                Leave blank to use today&apos;s date.
              </p>
            </div>
            <button
              onClick={runDemo}
              disabled={loading}
              className="px-4 py-2 bg-specwerkRed text-white text-[11px] font-semibold uppercase tracking-[0.18em] hover:bg-specwerkBlack transition disabled:opacity-50"
            >
              {loading ? "Running..." : "Run Invoice Reconciliation"}
            </button>
          </div>

          {result && (
            <div className="mt-4 space-y-3">
              {!result.ok && (
                <div className="border border-red-400 bg-red-50 text-sm text-red-700 px-3 py-2 rounded-md">
                  Error: {result.error ?? "Unknown error"}
                </div>
              )}

              {result.ok && (
                <>
                  <div className="text-xs text-specwerkBlack/60 font-mono">
                    Run date:{" "}
                    <span className="text-specwerkBlack/90">
                      {result.date ?? date || new Date().toISOString().slice(0, 10)}
                    </span>
                  </div>
                  <div className="grid md:grid-cols-3 gap-3 mt-2">
                    <div className="bg-specwerkBlack/3 border border-specwerkLine/60 rounded-panel overflow-hidden">
                      <div className="px-3 py-2 border-b border-specwerkLine/60 text-[11px] uppercase tracking-[0.18em] text-specwerkBlack/70">
                        Step 1 · Invoices
                      </div>
                      <pre className="text-[11px] bg-black/90 text-white p-2 overflow-x-auto">
                        {JSON.stringify(result.steps?.fetch_invoices || {}, null, 2)}
                      </pre>
                    </div>
                    <div className="bg-specwerkBlack/3 border border-specwerkLine/60 rounded-panel overflow-hidden">
                      <div className="px-3 py-2 border-b border-specwerkLine/60 text-[11px] uppercase tracking-[0.18em] text-specwerkBlack/70">
                        Step 2 · Payments
                      </div>
                      <pre className="text-[11px] bg-black/90 text-white p-2 overflow-x-auto">
                        {JSON.stringify(result.steps?.fetch_payments || {}, null, 2)}
                      </pre>
                    </div>
                    <div className="bg-specwerkBlack/3 border border-specwerkLine/60 rounded-panel overflow-hidden">
                      <div className="px-3 py-2 border-b border-specwerkLine/60 text-[11px] uppercase tracking-[0.18em] text-specwerkBlack/70">
                        Step 3 · Reconciliation
                      </div>
                      <pre className="text-[11px] bg-black/90 text-white p-2 overflow-x-auto">
                        {JSON.stringify(recon, null, 2)}
                      </pre>
                    </div>
                  </div>

                  {summary && (
                    <div className="mt-3 bg-white border border-specwerkLine/80 rounded-panel">
                      <div className="px-3 py-2 border-b border-specwerkLine/60 flex items-center justify-between">
                        <div className="text-[11px] uppercase tracking-[0.18em] text-specwerkBlack/70">
                          Step 4 · Agent Summary
                        </div>
                        <Pill tone="default">Agent</Pill>
                      </div>
                      <div className="px-3 py-3 text-sm text-specwerkBlack/85 whitespace-pre-line">
                        {summary}
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          )}
        </CardBody>
      </Card>
    </div>
  );
}

