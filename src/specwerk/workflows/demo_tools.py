from __future__ import annotations

from typing import Any, Dict, List
from datetime import date


def fetch_invoices(params: Dict[str, Any]) -> Dict[str, Any]:
    # Fake invoices
    day = params.get("date", str(date.today()))
    invoices: List[Dict[str, Any]] = [
        {"id": "INV-001", "customer": "Acme", "amount": 100.0, "date": day},
        {"id": "INV-002", "customer": "Globex", "amount": 200.0, "date": day},
    ]
    return {"invoices": invoices}


def fetch_payments(params: Dict[str, Any]) -> Dict[str, Any]:
    day = params.get("date", str(date.today()))
    payments: List[Dict[str, Any]] = [
        {"id": "PAY-001", "invoice_id": "INV-001", "amount": 100.0, "date": day},
    ]
    return {"payments": payments}


def slack_post_message(params: Dict[str, Any]) -> Dict[str, Any]:
    # For MVP, just echo the message
    channel = params.get("channel", "#unknown")
    text = params.get("text", "")
    print(f"[SLACK MOCK] {channel}: {text}")
    return {"ok": True}

