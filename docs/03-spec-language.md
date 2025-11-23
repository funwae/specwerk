# Spec Language

This document defines the **SpecWerk spec language** for workflow and tool specs.

---

## 1. Workflow Specs

Workflow specs are written in YAML (JSON compatible) and contain:

- `workflow`
- `agent` (or `agents` in future)
- `tools`
- `logging`

### 1.1 Top-Level Layout

```yaml
workflow:
  name: "invoice_reconciliation"
  description: "Daily reconciliation of ERP invoices vs bank payments."
  schedule: "0 3 * * *"
  parameters:
    - name: "date"
      type: "string"
      format: "date"
      required: true
  steps:
    - id: fetch_invoices
      ...

agent:
  name: "default_agent"
  model:
    provider: "openai"
    model_id: "gpt-5.1"
  max_tokens: 2048
  temperature: 0.2
  max_steps: 8

tools:
  - name: "erp.fetch_invoices"
    type: "mcp"
    server: "mcp://erp"
  - name: "bank.fetch_payments"
    type: "mcp"
    server: "mcp://bank"
  - name: "slack.post_message"
    type: "mcp"
    server: "mcp://slack"

logging:
  run_log_path: "runs/invoice-recon/"
  redact:
    - "bank_account_number"
    - "customer_email"
```

---

## 2. Workflow Section

### 2.1 `workflow.name` and `description`

* `name`: machine-friendly identifier (no spaces)
* `description`: human-friendly explanation (1–3 sentences)

### 2.2 `workflow.schedule`

* Standard cron string, or `"manual"` if not scheduled.
* For MVP, schedule is advisory; external cron may call the runtime.

### 2.3 `workflow.parameters`

List of parameters required at run-time.

```yaml
parameters:
  - name: "date"
    type: "string"
    format: "date"
    required: true
```

Supported types:

* `string`
* `number`
* `boolean`
* `object`
* `array`

### 2.4 `workflow.steps`

Each step has:

* `id` (string, unique)
* `type` (`tool`, `code`, `agent`)
* Additional fields depending on type
* Optional `input_from` and `prompt_template`

#### 2.4.1 Tool Steps

```yaml
- id: fetch_invoices
  type: tool
  tool: "erp.fetch_invoices"
  params:
    date: "{{ workflow.parameters.date }}"
```

* `tool`: name of configured tool
* `params`: literal values or templates referencing:
  * `workflow.parameters.*`
  * Outputs from previous steps via `steps.<id>.output.*` (engine injects these)

#### 2.4.2 Code Steps

```yaml
- id: reconcile
  type: code
  function: "workflows.invoice_recon.match_invoices"
  input_from:
    - fetch_invoices
    - fetch_payments
```

* `function`: Python path to function implementing this step.
* `input_from`: list of step IDs whose outputs should be merged into `input`.

The engine will pass a dict to the function:

```python
{
  "fetch_invoices": { ...output... },
  "fetch_payments": { ...output... },
  "parameters": { ...workflow parameters... }
}
```

#### 2.4.3 Agent Steps

```yaml
- id: summarize
  type: agent
  agent: "default_agent"
  input_from:
    - reconcile
  prompt_template: |
    You are an accounting assistant.
    Given the reconciliation result below, write a brief summary for the finance
    team including:
    - total invoices
    - total matched payments
    - list of unmatched items
    Reconciliation result:
    {{ steps.reconcile.output | to_json }}
```

* `agent`: name of agent configuration (for MVP, `agent` section defines a single agent).
* `input_from`: steps whose outputs are available to the template.
* `prompt_template`: Jinja-like templating language with a few built-ins:
  * `workflow.parameters`
  * `steps.<id>.output`
  * Filters: `to_json`, `truncate`, etc.

The engine:

1. Renders `prompt_template` with context.
2. Calls the LLM.
3. Stores the LLM output in `steps.summarize.output.text`.

---

## 3. Agent Section

For MVP, a single agent:

```yaml
agent:
  name: "default_agent"
  description: "General-purpose workflow assistant."
  model:
    provider: "openai"
    model_id: "gpt-5.1"
  temperature: 0.2
  max_tokens: 2048
  max_steps: 8
  tool_policy:
    allowed_tools:
      - "erp.fetch_invoices"
      - "bank.fetch_payments"
      - "slack.post_message"
```

* `model.provider`: `"openai"`, `"anthropic"`, `"local"`, etc.
* `tool_policy.allowed_tools`: optional extra guardrail – LLM cannot call tools outside this list when toolcalling is enabled inside agent steps (future extension).

Later we can support `agents: [...]` with multiple agent profiles.

---

## 4. Tools Section

Tools are declared at workflow level:

```yaml
tools:
  - name: "erp.fetch_invoices"
    type: "mcp"
    server: "mcp://erp"
  - name: "bank.fetch_payments"
    type: "mcp"
    server: "mcp://bank"
  - name: "slack.post_message"
    type: "mcp"
    server: "mcp://slack"
```

Fields:

* `name`: fully-qualified tool name.
* `type`: `"mcp"` or `"internal"`.
* `server`: MCP URI (for `mcp` type).
* `function`: Python path (for `internal` type).
* `host`: optional host designation (`linux-container`, `windows-rpa`, etc.).

The **tool spec** (for Tool Forge) is defined separately; see [`05-tool-forge.md`](./05-tool-forge.md).

---

## 5. Logging Section

```yaml
logging:
  run_log_path: "runs/invoice-recon/"
  redact:
    - "bank_account_number"
    - "customer_email"
  record_agent_prompts: true
  record_agent_responses: true
```

* `run_log_path`: directory where JSONL logs for runs are stored.
* `redact`: list of field names to redact in logs.
* `record_agent_prompts` / `record_agent_responses`:
  * If `false`, runtime stores `"REDACTED"` instead of actual text.

---

## 6. Tool Spec Language (for Tool Forge)

Tool specs live under `specs/tools/*.yaml`.

Example:

```yaml
tool:
  name: "erp.fetch_invoices"
  description: "Fetch invoices from AcmeERP by date range."
  language: "python"
  host: "docker"
  transport: "http"  # within the MCP server implementation
  input_schema:
    type: object
    properties:
      date:
        type: string
        format: date
    required: ["date"]
  output_schema:
    type: array
    items:
      type: object
      properties:
        id: { type: string }
        customer: { type: string }
        amount: { type: number }
        due_date: { type: string, format: date }
      required: ["id", "customer", "amount", "due_date"]
  security:
    auth: "env_api_key"
    secrets:
      - "ACME_ERP_API_KEY"
```

Tool Forge uses this to generate:

* An MCP server project
* Boilerplate HTTP calls
* Type-checked I/O
* Unit tests

See [`05-tool-forge.md`](./05-tool-forge.md) for details.

