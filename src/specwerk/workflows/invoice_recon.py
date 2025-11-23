from __future__ import annotations

from typing import Any, Dict, List


def match_invoices(input_context: Dict[str, Any]) -> Dict[str, Any]:
    invoices: List[Dict[str, Any]] = input_context["steps"]["fetch_invoices"]["output"]["invoices"]
    payments: List[Dict[str, Any]] = input_context["steps"]["fetch_payments"]["output"]["payments"]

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

