# Runtime Design

This document details the behavior of the SpecWerk runtime engine.

---

## 1. Runtime Entry Points

### 1.1 CLI

- `specwerk run <spec_path> [--params ...]`
- `specwerk server` – start HTTP server
- `specwerk validate <spec_path>`

### 1.2 HTTP API (MVP)

Base URL: `/api`

Endpoints:

- `GET /api/workflows`
- `GET /api/workflows/{workflow_id}`
- `POST /api/workflows/{workflow_id}/run`
- `GET /api/runs/{run_id}`
- `GET /api/runs?workflow_id=...`
- `GET /api/tools`

All responses are JSON.

---

## 2. Workflow Engine

### 2.1 Lifecycle

1. **Spec Resolution**

   - Identify spec file by `workflow_id` or path.
   - Load YAML.
   - Validate using `WorkflowSpec` model.
   - Cache parsed spec for reuse.

2. **Run Context Initialization**

   Create a `WorkflowExecutionContext`:

   ```python
   context = WorkflowExecutionContext(
       workflow_id="invoice_reconciliation",
       spec=spec,
       parameters=user_parameters,
       state={},
       step_results={},
       run_id=uuid4(),
       started_at=now(),
   )
   ```

3. **Step Execution Loop**

   For each step in `spec.workflow.steps`:

   * Build `StepInputContext`
   * Execute based on `step.type`
   * Capture `StepOutput`
   * Update `context.step_results`
   * Append `StepLog` to `RunLog`

4. **Completion**

   * Mark run as `success` or `error`.
   * Flush run log to JSONL file.
   * Return final result to CLI / HTTP client.

### 2.2 Step Input Resolution

For a given step:

1. Start with:
   * `parameters` (user input)

2. If `input_from` is defined:
   * For each referenced step ID, add:
     * `steps.<id>.output`

3. The result is a dict passed to the step executor.

Example for `reconcile`:

```python
input_context = {
  "parameters": {"date": "2025-11-21"},
  "steps": {
    "fetch_invoices": { "output": ... },
    "fetch_payments": { "output": ... }
  }
}
```

---

## 3. Step Types

### 3.1 Tool Step Execution

* Resolve `ToolConfig` by `step.tool`.
* Build `ToolCallRequest` from `step.params` (template-rendered).
* Use `ToolInvoker` to call:
  * MCP: via `McpClient`
  * Internal: Python function via `importlib`

Error handling:

* If tool call fails:
  * Record error in `StepLog.error`.
  * Abort run (MVP behavior).

### 3.2 Code Step Execution

* Import `function` (Python path).
* Call:

  ```python
  output = function(input_context)
  ```

* Enforce that `output` is JSON-serializable (via `pydantic.jsonable_encoder`).

Errors:

* Propagate exceptions to `StepLog.error` and abort.

### 3.3 Agent Step Execution

* Build context:
  * `parameters`
  * `steps.<id>.output`

* Render `prompt_template` using Jinja2-like engine.

* Use `Agent` abstraction to call model:

  ```python
  response = agent.complete(prompt)
  ```

* Store:

  ```python
  step_output = {"text": response.text}
  ```

(For MVP, no toolcalling inside agent steps; that can be added later.)

---

## 4. Agent Implementation

### 4.1 Agent Config

The runtime uses provider-specific clients:

* `OpenAIAgentClient`
* `AnthropicAgentClient`
* `LocalModelClient`

Each implements:

```python
class AgentClient(Protocol):
    def complete(self, prompt: str, **kwargs) -> AgentResponse:
        ...
```

### 4.2 Token & Step Limits

The runtime enforces:

* `max_tokens` per call.
* `max_steps` per agent-internal loop (future when toolcalling is added).

For MVP, we use single-call completions with no internal agent loop.

---

## 5. Logging

### 5.1 Run Log Format

Each run writes a file:

`{run_log_path}/{run_id}.jsonl`

The first line is a `RunHeader`:

```json
{
  "run_id": "uuid",
  "workflow_id": "invoice_reconciliation",
  "spec_version": "git:abc123",
  "started_at": "2025-11-22T03:01:02Z",
  "parameters": {...}
}
```

Each subsequent line is a `StepLog` JSON object.

### 5.2 Redaction

Before writing logs:

* Traverse JSON structures.
* For any key matching a `logging.redact` entry:
  * Replace value with `"REDACTED"`.

If `record_agent_prompts` / `record_agent_responses` is `false`, replace with `"REDACTED"`.

---

## 6. Error Handling & Status Codes

### 6.1 CLI

* Exit code `0` on success.
* Non-zero on error:
  * Prints summary and pointer to run log.

### 6.2 HTTP

* `POST /api/workflows/{id}/run`:
  * `202 Accepted` with `{"run_id": "..."}`

* `GET /api/runs/{run_id}`:
  * `200` with run status and summary
  * `500` for internal errors

Statuses:

* `pending`
* `running`
* `success`
* `error`

---

## 7. Concurrency & Scaling

MVP:

* One process, sequential step execution per run.
* Multiple runs may be served concurrently via async I/O (e.g., FastAPI).

Scale-out (future):

* Use a distributed queue for runs.
* Scale multiple runtime workers.
* GUI reads from central run log store (S3, database, etc.).

