# SpecWerk Studio (GUI) Design

SpecWerk Studio is the web-based GUI for designing, running, and monitoring SpecWerk workflows.

This document defines the UX, routes, and visual language.

---

## 1. Goals

- Make complex workflows **visually understandable**.
- Allow non-experts (ops, finance, legal) to inspect workflows and runs.
- Provide a smooth UX for developers and platform engineers.
- Reflect SpecWerk's ethos: **minimal, precise, industrial**.

---

## 2. Tech Stack

- **Frontend**
  - React + TypeScript
  - Next.js (or Vite/SPA – flexible, but we assume Next.js for SSR friendliness)
  - TailwindCSS for styling
  - UI components (shadcn/ui or similar)

- **Backend API**
  - SpecWerk Runtime HTTP API

The GUI is packaged as a separate frontend served either:

- From the runtime (reverse-proxy / static hosting), or
- From a separate web server pointing at the runtime API.

---

## 3. Visual Language

Aesthetic inspirations:

- Early Kraftwerk album covers:
  - **Bold red**, **black**, **white**, **light gray**
  - Simple geometric shapes
  - Grid alignment
  - Minimalist typography

Design tokens:

- Primary color: `#e50012` (deep red)
- Accent: `#111111` (nearly black)
- Background: `#f5f5f5`
- Typography:
  - Headlines: geometric sans (e.g., Space Grotesk / similar)
  - Body: system sans (Inter / SF Pro)

UI principles:

- Clear typographic hierarchy.
- No skeuomorphism; flat, clean design.
- Use color sparingly to indicate status and focus:
  - Green for success
  - Amber for warnings
  - Red for failures

---

## 4. Routes & Screens

### 4.1 `/` – Dashboard

**Purpose:** High-level status overview.

Sections:

- **Workflow Status**
  - Cards for each workflow:
    - Name
    - Description
    - Next scheduled run (if any)
    - Last run status

- **Recent Runs**
  - Table of last N runs:
    - Workflow
    - Run ID
    - Status
    - Duration
    - Started at

- **Alerts**
  - List of failed runs in the last 24h.

Actions:

- Click workflow → `/workflows/{workflow_id}`
- Click run → `/runs/{run_id}`

### 4.2 `/workflows` – Workflow List

Table:

- Name
- Description
- Schedule
- Owner (optional metadata)
- Last run status

Actions:

- Click row → `/workflows/{workflow_id}`

### 4.3 `/workflows/{workflow_id}` – Workflow Detail

Layout:

- Left: workflow metadata
- Right: tabbed interface

Tabs:

1. **Graph**
   - Visual DAG of steps:
     - Nodes styled by type (tool, code, agent)
     - Arrows showing data flow (`input_from`)
   - Hover node → show step info.
   - Click node → open step config sidebar.

2. **Spec**
   - Read-only (by default) view of the underlying YAML spec.
   - Code editor with syntax highlighting.

3. **Runs**
   - Filterable table of runs for this workflow.

4. **Tools**
   - View tools used by this workflow:
     - Name
     - Type (MCP/internal)
     - Host

Primary actions:

- **Run Now** button:
  - Opens modal to enter parameters.
  - Shows confirmation then links to new run page.

### 4.4 `/runs/{run_id}` – Run Detail

Layout:

- Left: Run summary panel
  - Workflow
  - Run ID
  - Status badge
  - Started / finished times
  - Duration
  - Parameters

- Right: Step timeline

Timeline:

- Vertical list of steps in execution order.
- Each step:
  - Step ID + type icon
  - Status (success, error)
  - Duration
  - Expand/collapse for details.

Step details:

- Input (with redacted fields hidden or masked).
- Output (same).
- For tool steps:
  - Tool name
  - Raw tool request/response (JSON, pretty-printed).
- For agent steps:
  - Prompt (if not redacted)
  - Response
  - Token usage (if available)

Top-right actions:

- Download full log (JSONL).
- Copy `curl` command to replay the run.

### 4.5 `/tools` – Tool Registry

Table listing known tools:

- Name
- Type
- Host
- Last updated (from git/metadata)
- Linked tool spec (if exists)

Clicking a tool opens a detail view:

- Basic info
- Link to tool spec
- Link to Git repo for MCP server

### 4.6 `/forge` – Tool Forge

Tabs:

1. **Tool Specs**
   - List of tool specs from `specs/tools/`.
   - Buttons:
     - "Generate Scaffold"
     - "Update Tests"

2. **Generation History**
   - Table of past Tool Forge runs:
     - Tool name
     - Status (success, error)
     - Files generated
     - LLM model used

A panel shows generation logs/errors when you select a run.

---

## 5. Interaction Flows

### 5.1 Ops Person Debugging a Failure

1. Goes to `/` and sees alert.
2. Clicks failed run → `/runs/{run_id}`.
3. Sees error on step `fetch_invoices`.
4. Expands step:
   - Sees tool request/response.
   - Error: "ERP API 500 – Internal Server Error"
5. Conclusion: infrastructure issue, not AI hallucination.

### 5.2 Engineer Reviewing a New Workflow

1. Goes to `/workflows` → selects new workflow.
2. Views Graph tab:
   - Steps visually make sense.
3. Views Spec tab:
   - Scans YAML.
4. Runs a test run from the UI.
5. Watches run in real-time as steps complete.

### 5.3 Finance Lead Inspecting Automation

1. Goes to `/workflows/invoice_reconciliation`.
2. Reads description and step list.
3. Looks at last few runs in Runs tab.
4. Opens a run and reviews:
   - Summary from agent step.
   - Unmatched invoices list.
5. Gains trust in the system.

---

## 6. Error States & UX Considerations

- Use **inline, human-readable error messages**.
- Never display raw stack traces to non-admin users.
- For agent steps, if prompt/response are redacted:
  - Show a message: "Redacted by policy – see admin or logs."

---

## 7. Accessibility

- Keyboard navigation for all interactive elements.
- High contrast mode.
- Proper ARIA roles for component library.

