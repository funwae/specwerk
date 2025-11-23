# Testing & QA

This document defines testing strategies for SpecWerk itself and workflows built on top of it.

---

## 1. Testing SpecWerk Core

Standard Python project practices:

- Unit tests:
  - `config` parsing and validation
  - `workflow_engine` step execution logic
  - `agent` wrappers (mocking provider APIs)
  - `tools` registry and MCP client

- Integration tests:
  - End-to-end run of sample workflow (`invoice-recon.yaml`) with mock tools.

- Continuous Integration:
  - `pytest`
  - `mypy`
  - `ruff`/`flake8`

---

## 2. Testing Workflows

Workflows are primarily data + orchestration; test them by:

### 2.1 Dry Runs

- Use mock tools:
  - Tools that return fixture data.

- Run workflow with sample parameters.

- Assert on final step outputs.

Possible interface:

```bash
specwerk test specs/invoice-recon.yaml --fixtures examples/invoice_recon/fixtures/
```

### 2.2 Scenario Tests

Define scenario files:

```yaml
scenario:
  name: "All invoices matched"
  workflow: "invoice_reconciliation"
  parameters:
    date: "2025-11-21"
  fixtures:
    fetch_invoices: "fixtures/invoices_all_matched.json"
    fetch_payments: "fixtures/payments_all_matched.json"
  expected:
    reconcile:
      unmatched_invoices: []
```

Test runner:

* Injects fixtures into tool steps.
* Validates expected outputs.

---

## 3. Testing Tools

For MCP tools generated via Tool Forge:

* Unit tests:
  * Input validation
  * Output conforms to schema
  * Proper error handling

* Integration tests:
  * Calls to actual dependencies (staging ERP, sandbox environments).

Use environment-specific configuration to control endpoints.

---

## 4. Testing Agent Behavior

LLM behavior is non-deterministic, but we can still test:

* That prompts compile correctly (no missing variables).
* That responses can be parsed if structured outputs are used (future).
* Basic smoke tests to ensure agents don't error out.

For more robust testing, use:

* Golden files: store example agent outputs and check for regressions within tolerance.
* Qualitative review for critical prompts.

---

## 5. QA for GUI

* Component-level tests (React Testing Library).
* E2E tests (Playwright/Cypress):
  * Viewing workflow graph.
  * Triggering a test run.
  * Viewing a run detail.
  * Tool Forge page interactions.

Ensure:

* GUI degrades gracefully when API is down (clear errors).
* Accessibility basics (tab navigation, ARIA labels).

