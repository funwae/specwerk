# Logging & Observability

This document defines logging, metrics, and tracing for SpecWerk.

---

## 1. Goals

- Make every workflow run observable.
- Enable quick root cause analysis.
- Integrate with existing monitoring tools.

---

## 2. Logs

### 2.1 Runtime Logs

Categories:

- **Application logs** (stdout/stderr):
  - Structured JSON logs for:
    - Startup/shutdown
    - API requests and responses (metadata only)
    - Errors and exceptions

- **Run logs** (JSONL per run):
  - Detailed step-by-step execution (see `docs/04-runtime.md`).

Configuration:

- Log level: `DEBUG`, `INFO`, `WARN`, `ERROR`.
- Log sink:
  - Console (for dev)
  - File
  - Forwarded to ELK/Datadog/etc.

### 2.2 Run Log Schema

Reiterated from Runtime doc:

- `RunHeader` record
- `StepLog` records

GUI reads run logs via the runtime API (runtime can aggregate them from disk or a log store).

---

## 3. Metrics

Expose basic metrics via:

- `/metrics` endpoint (Prometheus format) or
- Integration with whatever metric system you use.

Key metrics:

- **Workflow-level**
  - `specwerk_workflow_runs_total{workflow_id, status}`
  - `specwerk_workflow_run_duration_seconds{workflow_id}` (histogram)

- **Step-level**
  - `specwerk_step_duration_seconds{workflow_id, step_id}` (histogram)
  - `specwerk_step_errors_total{workflow_id, step_id}`

- **Agent-level**
  - `specwerk_agent_calls_total{model_provider, model_id}`
  - `specwerk_agent_tokens_total{model_provider, model_id, type="prompt|completion"}`

- **Tool-level**
  - `specwerk_tool_calls_total{tool_name, status}`
  - `specwerk_tool_duration_seconds{tool_name}`

---

## 4. Tracing

Optional but recommended:

- Instrument key parts of runtime with OpenTelemetry.
- For each run:
  - Create a trace with spans for:
    - Each step
    - Each tool call
    - Each agent call

This allows:

- Viewing end-to-end execution in tools like Jaeger, Honeycomb, etc.
- Correlating SpecWerk activity with other services.

---

## 5. GUI Integration

The GUI should:

- Show high-level metrics:
  - Workflow success rates
  - Average run durations
  - Recent error counts

- For a specific run:
  - Pull logs via API
  - Optionally link out to traces in external tools.

---

## 6. Retention & Storage

Run logs can be:

- Stored locally in `run_log_path` (dev/small deployments).
- Shipped to:
  - Object storage (S3, GCS)
  - Log platforms

Retention is configured by your org; SpecWerk's job is to:

- Produce well-structured logs.
- Make no assumptions about deletion policy.

