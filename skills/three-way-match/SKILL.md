---
name: three-way-match
description: |
  Cross-checks a structured invoice against its referenced Purchase Order (PO)
  and Delivery Note to verify item, quantity, and price all line up. Use when
  the user asks to "match", "verify", "reconcile", or "cross-check" an invoice
  against PO/delivery data.
  Do NOT use for raw/unstructured invoices (run invoice-extraction first), and
  do NOT use this to approve payment (that's approval-draft's job).
version: 1.0.0
license: MIT
allowed-tools: [Read]
metadata:
  author: rifqi-zaghlul
  tier: read-only
---

# three-way-match

## When to use
- You already have a structured invoice dict (from invoice-extraction)
- The invoice references a po_reference that should exist in data/po.csv

## When NOT to use
- Invoice has no po_reference at all (flag as "no PO" instead of matching)

## Workflow
1. Run `scripts/match.py <invoice_json>` (or pass dict programmatically)
2. Script fetches the matching PO row + Delivery Note row (via MCP stub in
   production, via data/po.csv + data/delivery.csv in this MVP)
3. Compares: item name, qty_invoiced vs qty_received vs qty_ordered, and
   unit_price vs po unit_price
4. Returns a structured match report with `status`: "MATCH", "PRICE_MISMATCH",
   "QTY_EXCEEDS_DELIVERY", "QTY_EXCEEDS_PO", or "PO_NOT_FOUND"

## Output format
```json
{
  "status": "PRICE_MISMATCH",
  "po_number": "PO-1003",
  "expected_unit_price": 1800000,
  "invoiced_unit_price": 2200000,
  "delta_pct": 22.2,
  "details": "Invoiced price is 22.2% higher than PO price"
}
```

## Anti-patterns to avoid
- Don't silently "round" or "tolerate" mismatches — surface the exact delta and
  let approval-draft / a human decide on tolerance thresholds
