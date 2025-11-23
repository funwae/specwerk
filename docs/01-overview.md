# SpecWerk Overview

SpecWerk is an **automation kernel** for AI-powered workflows.

It is designed for organizations that want to systematically **replace human-operated processes with AI** while preserving:

- Reliability
- Auditability
- Security
- Maintainability

This document explains SpecWerk in executive and architecture language.

---

## 1. Problem SpecWerk Solves

Most "AI agent" systems today are:

- **Conversation-first** – workflows emerge from chat between agents
- **Prompt-heavy** – logic encoded in prompts instead of code
- **Difficult to audit** – decisions buried in transcripts
- **Hard to debug** – failures are emergent behavior, not broken steps

This is acceptable for research and prototypes, but not when:

- AI is performing **financial operations**
- AI is **contacting customers** on your behalf
- AI is executing **compliance-sensitive workflows**

SpecWerk addresses this by making:

- **Specs** the source of truth
- **Code & tools** the place where logic lives
- **LLMs** a narrow layer of judgment and language

---

## 2. Core Principles

1. **Spec-first, code-second, model-third**

   - The **spec** defines:
     - What the workflow is
     - Which steps exist and in what order
     - Which tools and agents are allowed
   - **Code** implements deterministic tools and workflow logic.
   - **Models** are used only where judgment or natural language is needed.

2. **Determinism by default**

   - Workflows are **deterministic state machines**.
   - Non-determinism is isolated inside agent steps with clear boundaries.

3. **Build-time vs runtime separation**

   - **Tool Forge (build-time)**: AI helps generate or update tools as code.
   - **Runtime**: Only approved, versioned tools are used. No live self-modification.

4. **Auditability**

   - Every run generates a **structured log**:
     - workflow spec version
     - tool versions
     - parameters and results (with redaction)
     - agent prompts and responses (configurable redaction)

5. **Interoperability**

   - Tools are exposed via **MCP** where possible.
   - SpecWerk can sit alongside existing frameworks:
     - You can call LangGraph-based services as tools.
     - You can embed SpecWerk inside another orchestration layer.

---

## 3. High-Level Architecture

SpecWerk consists of four main components:

1. **Workflow Specs**

   - YAML/JSON documents
   - Version-controlled
   - Treated as "living SOPs"

2. **Runtime Engine**

   - Loads specs
   - Executes workflows
   - Manages agents, tools, and state
   - Exposes a simple HTTP API

3. **Tool Forge**

   - AI-assisted scaffolding for tools
   - Generates MCP servers + tests from tool specs
   - Integrates with your CI/CD pipeline

4. **SpecWerk Studio (GUI)**

   - Visualizes workflows as graphs
   - Shows run history and logs
   - Provides forms to trigger runs
   - Includes Tool Forge views for tool design

---

## 4. Example: Invoice Reconciliation

**Business goal**: Automate daily reconciliation between ERP invoices and bank payments.

**Current human process**:

1. Export invoices from ERP.
2. Export bank transactions.
3. Manually match invoices and payments.
4. Flag discrepancies.
5. Email finance team.

**SpecWerk approach**:

- **Workflow spec**:
  - `fetch_invoices` (tool call)
  - `fetch_payments` (tool call)
  - `reconcile` (deterministic code)
  - `summarize` (agent step for natural language summary)
  - `notify` (tool call to Slack or email)

- **Tools**:
  - `erp.fetch_invoices`
  - `bank.fetch_payments`
  - `slack.post_message`

- **Agent**:
  - One agent with a clear prompt, used in a single step to produce a human-readable summary.

The result is:

- A **daily automation** that matches the existing business process.
- A spec that finance + engineering can review together.
- Logs that can be audited months later.

See [`11-example-invoice-recon.md`](./11-example-invoice-recon.md) for full details.

---

## 5. Where SpecWerk Fits in Your Stack

SpecWerk is not a replacement for:

- Your primary application stack (microservices, databases)
- Your ETL/ELT pipelines
- Your monitoring stack

SpecWerk is:

- A **workflow brain** that coordinates:
  - LLM calls
  - Deterministic tools
  - Your existing services

You can deploy SpecWerk as:

- A single container alongside your existing systems
- A small cluster if you have many workflows
- Integrated into an internal developer platform

---

## 6. How to Pilot SpecWerk

To evaluate SpecWerk:

1. **Choose one or two critical but bounded workflows**:
   - Invoice reconciliation
   - Support ticket triage
   - KYC document checks
   - Lead enrichment

2. **Express them as workflow specs**.

3. **Implement tools** via Tool Forge + your team.

4. **Run for 2–4 weeks** in parallel with humans ("shadow mode").

5. **Compare**:
   - Completion rate
   - Errors
   - Time saved
   - Human interventions

If successful, you can scale to more workflows and integrate SpecWerk deeper into your internal platform.

