# Roadmap

SpecWerk MVP focuses on:

- Spec-first workflows
- Deterministic runtime
- Tool Forge
- GUI

This document lists planned extensions.

---

## 1. Near-Term

1. **Multiple Agents**
   - `agents: []` section in specs.
   - Agent selection per step.

2. **Agent Toolcalling**
   - Allow agent steps to call a limited set of tools.
   - Strict step and token budgets.
   - Logs capture toolcall traces.

3. **Graph Workflows**
   - Add `when` clauses to steps:
     - Conditional execution based on previous outputs.
   - Support branching and joins (still defined declaratively in spec).

4. **RBAC & Auth**
   - Integrate runtime and GUI with SSO.
   - Role-based permissions for operations.

5. **Spec Editor in GUI**
   - Read-only spec view → optional in-browser editor.
   - Controlled integration with git (e.g., via API hooks).

---

## 2. Mid-Term

1. **Multi-Environment Support**
   - Environment-specific configs:
     - `dev`, `staging`, `prod`.
   - Per-environment tool mappings.

2. **Template Library**
   - Predefined workflow templates:
     - Invoice recon
     - Lead enrichment
     - Support triage
   - Tool templates for common SaaS APIs.

3. **Simulation Mode**
   - Run workflows against:
     - Fixtures
     - Synthetic data
   - Show hypothetical results.

4. **LangGraph / CrewAI Interop**
   - Allow a step type that calls into:
     - A LangGraph-based microservice.
     - A CrewAI "crew" as a tool.
   - Treat them as black-box tools from SpecWerk's perspective.

---

## 3. Long-Term

1. **Windows RPA Host Integration**
   - `host: "windows-rpa"` tools.
   - Bridge to existing RPA systems for legacy GUI apps.

2. **Policy Engine**
   - Declarative policies for:
     - Approval workflows (e.g., human-in-the-loop).
     - Execution constraints (work hours, regions).

3. **Analytics Layer**
   - Summaries of time saved.
   - Error trends by workflow.
   - Suggestions for new automation opportunities.

4. **Multi-Tenancy & SaaS Mode**
   - Harden SpecWerk for use as:
     - A managed service.
     - Multi-tenant automation platform.

---

## 4. Guiding Principles for Roadmap

- **Keep specs central and human-readable.**
- **Keep runtime deterministic first.**
- **Treat agents as helpers, not the system.**
- **Use MCP and open standards where feasible.**

