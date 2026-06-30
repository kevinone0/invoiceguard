---
name: invoice-extraction
description: |
  Parses a raw invoice (plain text exported from PDF/OCR) into structured JSON
  fields: invoice_number, date, vendor_name, npwp, po_reference, item, qty,
  unit_price, total. Use when the user provides a raw invoice file/text and asks
  to "extract", "parse", "read", or "process" an invoice.
  Do NOT use for PO documents, delivery notes, or already-structured JSON invoices.
version: 1.0.0
license: MIT
allowed-tools: [Read]
metadata:
  author: rifqi-zaghlul
  tier: read-only
---

# invoice-extraction

## When to use
- User uploads/pastes a raw invoice text and asks to extract fields
- Input is unstructured (free text), not already a JSON/dict

## When NOT to use
- Input is a PO or delivery note (use three-way-match instead, which reads those directly)
- Input is already structured JSON (skip straight to three-way-match)

## Workflow
1. Run `scripts/extract.py <path_to_invoice.txt>`
2. Script returns a JSON dict with the fields below
3. Pass the JSON dict forward to `three-way-match` and `compliance-check`

## Output format
```json
{
  "invoice_number": "INV-3001",
  "date": "2026-06-11",
  "vendor_name": "PT Mitra Komputama",
  "npwp": "01.234.567.8-901.000",
  "po_reference": "PO-1001",
  "item": "Laptop Lenovo ThinkPad",
  "qty": 5,
  "unit_price": 12500000,
  "total": 62500000
}
```

## Anti-patterns to avoid
- Don't hallucinate missing fields — return `null` if a field is genuinely absent
- Don't try to validate the data here (that's compliance-check's job); just extract
