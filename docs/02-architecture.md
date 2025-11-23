# SpecWerk Architecture

This document describes the technical architecture of SpecWerk.

---

## 1. Component Overview

SpecWerk consists of four primary subsystems:

1. **Spec Layer**
2. **Runtime Engine**
3. **Tool Forge**
4. **SpecWerk Studio (GUI)**

### 1.1 Spec Layer

Artifacts:

- Workflow specs (`specs/*.yaml`)
- Tool specs (`specs/tools/*.yaml`)
- Agent profiles (inline in workflow specs or separate files)

Properties:

- Versioned in git
- Reviewed via standard code review
- Validated by SpecWerk on load

### 1.2 Runtime Engine

A long-running service written in Python, providing:

- **Spec loading & validation**
- **Workflow execution engine**
- **Agent invocation**
- **Tool invocation (MCP & internal)**
- **HTTP API**
- **Run logging**

It can be run as:

- CLI (`specwerk run ...`)
- Daemon (`specwerk server`)

### 1.3 Tool Forge

A build-time service / CLI that:

- Reads **tool specs**
- Calls an LLM to:
  - Generate MCP tool code skeleton
  - Generate unit tests
- Writes a scaffold into `examples/<workflow>/tool_<name>_mcp_server/`

Your CI/CD pipeline:

- Runs tests
- Builds and deploys tool containers
- Registers them where needed (service discovery / MCP configuration)

### 1.4 SpecWerk Studio (GUI)

A web application that:

- Talks to Runtime Engine over HTTP (JSON)
- Renders:
  - Workflow list
  - Workflow graph view
  - Run list and details
  - Tool registry
  - Tool Forge designs and status

It is thematically styled:

- Clean grid-based layout
- Limited color palette (inspired by Kraftwerk album covers: bold reds, blacks, whites, and simple geometry)
- Typography optimized for at-a-glance reading

---

## 2. Logical Architecture

### 2.1 Request Flow

**Manual run:**

1. User triggers a workflow via GUI (or API):
   - `POST /api/workflows/{workflow_id}/run`

2. Runtime:
   - Loads spec from disk or cache
   - Validates input parameters
   - Instantiates `WorkflowExecutionContext`

3. Runtime executes steps in order:
   - Tool steps → `ToolInvoker`
   - Code steps → call Python function
   - Agent steps → `AgentInvoker`

4. Each step:
   - Writes to a `RunLog` object
   - Emits events (for WebSocket/GUI updates)

5. Upon completion:
   - The final state and logs are persisted
   - GUI updates the run view

**Scheduled run:**

- A simple scheduler (or external cron) hits the same endpoint with schedule-derived parameters.

### 2.2 Runtime Modules

- `config.py`
  - Data models for specs (Pydantic-based)
  - Validation rules

- `runtime/workflow_engine.py`
  - `WorkflowEngine`
  - `WorkflowExecutionContext`
  - Step execution logic

- `runtime/agent.py`
  - `Agent` abstraction (provider-agnostic)
  - Model clients (OpenAI, Anthropic, etc.)
  - Tool schema integration for LLM tool calls

- `runtime/logging.py`
  - Structured logging utilities
  - JSONL writer
  - Log redaction based on spec

- `tools/base.py`
  - `Tool` interface
  - `ToolRegistry`

- `tools/mcp_client.py`
  - MCP client implementation
  - Manages connections and schemas for MCP servers

- `tools/internal_tool.py`
  - Adapters for internal Python functions as tools

- `forge/*`
  - See [`05-tool-forge.md`](./05-tool-forge.md).

---

## 3. Data Models

### 3.1 Workflow Spec (simplified)

```python
class WorkflowStep(BaseModel):
    id: str
    type: Literal["tool", "code", "agent"]
    tool: Optional[str]
    function: Optional[str]
    agent: Optional[str]
    params: Dict[str, Any] = {}
    input_from: Optional[List[str]]
    prompt_template: Optional[str]

class WorkflowSpec(BaseModel):
    workflow: Dict[str, Any]
    agent: Dict[str, Any]
    tools: List[ToolConfig]
    logging: LoggingConfig
```

### 3.2 Tool Config

```python
class ToolConfig(BaseModel):
    name: str                      # e.g., "erp.fetch_invoices"
    type: Literal["mcp", "internal"]
    server: Optional[str]          # MCP URL, if type == "mcp"
    function: Optional[str]        # Python path, if type == "internal"
    host: Optional[str]            # e.g., "docker", "kubernetes", "windows-rpa"
```

### 3.3 Run Log Entry

```python
class StepLog(BaseModel):
    step_id: str
    step_type: str
    started_at: datetime
    finished_at: datetime
    input: Dict[str, Any]
    output: Dict[str, Any]
    tool_calls: List[ToolCallLog] = []
    agent_prompt: Optional[str]
    agent_response: Optional[str]
    error: Optional[str]
```

---

## 4. Execution Semantics

* Steps execute **sequentially** by default (MVP).
* `max_parallel_tools` in agent config (future) will allow parallel tool calls within an agent step.
* `input_from` defines data dependencies:
  * The engine merges outputs from referenced steps into the current step's context.
* Errors:
  * If a step errors and no `on_error` is specified, the run fails.
  * Future: add `on_error` strategies (`retry`, `skip`, `fallback_step`).

---

## 5. Extensibility

* **Multi-agent support**:
  Add multiple `agent` definitions and allow steps to choose `agent: "reviewer_agent"` etc.

* **Graph workflows**:
  Extend `steps` to allow conditional routing based on step outputs.

* **Host abstractions**:
  `host` field in tool config allows:
  * `linux-container`
  * `windows-rpa`
  * `serverless`
  * etc.

These are covered in [`12-roadmap.md`](./12-roadmap.md).

