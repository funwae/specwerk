# Example: Invoice Reconciliation Workflow

This document walks through the complete invoice reconciliation workflow included with SpecWerk.

---

## 1. Business Context

- Company: Mid-size SaaS vendor.
- Need: Daily reconciliation of:
  - Invoices from ERP (e.g., NetSuite, AcmeERP)
  - Payments from bank
- Goal: Identify:
  - Paid invoices
  - Unmatched invoices
  - Suspicious discrepancies

---

## 2. Workflow Spec

Path: `specs/invoice-recon.yaml`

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
      type: tool
      tool: "demo.fetch_invoices"
      params:
        date: "{{ parameters.date }}"

    - id: fetch_payments
      type: tool
      tool: "demo.fetch_payments"
      params:
        date: "{{ parameters.date }}"

    - id: reconcile
      type: code
      function: "specwerk.workflows.invoice_recon.match_invoices"
      input_from:
        - fetch_invoices
        - fetch_payments

    - id: summarize
      type: agent
      agent: "default_agent"
      input_from:
        - reconcile
      prompt_template: |
        You are an accounting assistant.
        You are given the daily reconciliation results:
        {{ steps.reconcile.output | to_json }}
        Write a clear summary for the finance team:
        - Total invoices
        - Total matched payments
        - Count and list of unmatched invoices
        - Any suspicious patterns worth checking
        Keep it under 200 words.

    - id: notify
      type: tool
      tool: "demo.slack_post_message"
      params:
        channel: "#finance-recon"
        text: "{{ steps.summarize.output.text }}"

agent:
  name: "default_agent"
  description: "General-purpose workflow assistant."
  model:
    provider: "openai"
    model_id: "gpt-4"
  max_tokens: 1024
  temperature: 0.2

tools:
  - name: "demo.fetch_invoices"
    type: "internal"
    function: "specwerk.workflows.demo_tools.fetch_invoices"

  - name: "demo.fetch_payments"
    type: "internal"
    function: "specwerk.workflows.demo_tools.fetch_payments"

  - name: "demo.slack_post_message"
    type: "internal"
    function: "specwerk.workflows.demo_tools.slack_post_message"

logging:
  run_log_path: "runs/invoice-recon/"
  redact:
    - "customer_email"
  record_agent_prompts: true
  record_agent_responses: true
```

---

## 3. Code Implementation

### 3.1 Reconciliation Function

Path: `src/specwerk/workflows/invoice_recon.py`

```python
from typing import Dict, Any, List

def match_invoices(input_context: Dict[str, Any]) -> Dict[str, Any]:
    invoices = input_context["steps"]["fetch_invoices"]["output"]["invoices"]
    payments = input_context["steps"]["fetch_payments"]["output"]["payments"]

    invoices_by_id = {inv["id"]: inv for inv in invoices}
    payments_by_invoice_id = {p["invoice_id"]: p for p in payments}

    matched = []
    unmatched_invoices = []
    unmatched_payments = []

    for inv_id, inv in invoices_by_id.items():
        payment = payments_by_invoice_id.get(inv_id)
        if payment and abs(payment["amount"] - inv["amount"]) < 0.01:
            matched.append({"invoice": inv, "payment": payment})
        else:
            unmatched_invoices.append(inv)

    for payment in payments:
        if payment["invoice_id"] not in invoices_by_id:
            unmatched_payments.append(payment)

    return {
        "matched": matched,
        "unmatched_invoices": unmatched_invoices,
        "unmatched_payments": unmatched_payments,
        "totals": {
            "num_invoices": len(invoices),
            "num_payments": len(payments),
            "num_matched": len(matched),
            "num_unmatched_invoices": len(unmatched_invoices),
            "num_unmatched_payments": len(unmatched_payments),
        },
    }
```

---

## 4. Tools

### 4.1 Demo Tools (Internal)

For MVP, we use internal Python functions that return mock data:

- `demo_tools.fetch_invoices()` – returns sample invoices
- `demo_tools.fetch_payments()` – returns sample payments
- `demo_tools.slack_post_message()` – prints to console (mock)

In production, these would be replaced with:
- MCP tools connecting to real ERP systems
- MCP tools connecting to bank APIs
- MCP tools connecting to Slack API

---

## 5. Testing

* Fixture files in `examples/invoice_recon/sample_data/`.
* Scenario tests:
  * All matched
  * Some unmatched
  * Extra payments

Use `specwerk test specs/invoice-recon.yaml --scenario scenarios/invoice-all-matched.yaml`, etc.

---

## 6. What This Example Proves

* Workflows can be expressed as **simple specs**.
* Deterministic logic lives in **code**.
* LLM is used as a **summarizer**, not the orchestrator.
* Logs capture everything necessary to audit what happened.

