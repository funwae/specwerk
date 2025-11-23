# SpecWerk

SpecWerk is an open-source **spec-first automation runtime** for building AI-powered workflows that enterprises can trust.

Instead of "five LLMs in a trench coat", SpecWerk gives you:

- **Deterministic workflows** defined in human-readable specs
- **Thin, auditable agents** that only handle judgment and language
- **Deterministic tools** exposed via MCP or native adapters
- A **Tool Forge** that lets AI help you build tools safely
- A **rich GUI** for designing, monitoring, and debugging workflows

SpecWerk is designed for companies that are serious about **replacing human workflows with AI** without sacrificing control, compliance, or debuggability.

---

## Key Concepts

- **Workflow Spec**
  A YAML/JSON file that defines:
  - Workflow name, purpose, and schedule
  - Ordered steps (tool, code, agent)
  - Which tools and agents are available
  - Logging and redaction rules

- **Runtime**
  A Python-based engine that:
  - Loads specs
  - Executes workflows deterministically
  - Uses LLMs only where explicitly configured
  - Produces structured run logs

- **Tool Forge**
  A build-time pipeline where:
  - You describe a desired tool in a **tool spec**
  - SpecWerk uses an LLM to scaffold MCP tool code + tests
  - Engineers review, complete, and deploy the tool

- **GUI (SpecWerk Studio)**
  A web UI that:
  - Visualizes workflows and specs
  - Lets you trigger runs and inspect logs
  - Helps you design and refine tools
  - Is themed with a clean, minimal, Kraftwerk-inspired aesthetic

---

## Why SpecWerk?

Most agent frameworks optimize for:

- Flexible multi-agent conversations
- Rapid experimentation

SpecWerk optimizes for:

- **Auditability** – specs are explicit, versioned, and human-readable
- **Determinism** – workflows have clear control flow
- **Safety** – tools are code, not prompts; Tool Forge separates build-time from runtime
- **Interoperability** – tools are exposed via MCP where possible

If you want to run experiments, use LangGraph, CrewAI, AutoGen, etc.

If you want to **replace back-office teams with AI and still sleep at night**, use SpecWerk.

---

## Quick Start

```bash
# 1. Install
pip install -e .

# 2. Run a sample workflow
specwerk run specs/invoice-recon.yaml --params '{"date":"2025-11-21"}'

# 3. Start the GUI (SpecWerk Studio)
specwerk server
# => API at http://localhost:8000/api

# In another terminal, start the frontend
cd web
npm install
npm run dev
# => opens http://localhost:3000
```

The sample [`specs/invoice-recon.yaml`](./specs/invoice-recon.yaml) demonstrates:

* A daily invoice reconciliation flow
* Internal tools (demo implementations)
* A summarizing agent step
* Slack notification
* Run logs visible in the GUI

---

## Repository Structure

```text
specwerk/
  README.md
  LICENSE
  pyproject.toml
  specs/
    invoice-recon.yaml
  docs/
    01-overview.md
    02-architecture.md
    ...
  src/specwerk/
    config.py
    runtime/
      runner.py
      workflow_engine.py
      agent.py
      logging.py
      server.py
    tools/
      base.py
      mcp_client.py
      internal_tool.py
    forge/
      tool_spec.py
      codegen.py
      testgen.py
      scaffold.py
  web/
    app/
      layout.tsx
      page.tsx
      ...
```

See [`docs/README.md`](./docs/README.md) to understand how SpecWerk fits into your organization.

