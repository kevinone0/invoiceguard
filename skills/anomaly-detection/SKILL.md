---
name: anomaly-detection
description: |
  Scans an invoice for fraud/error signals that three-way-match alone won't
  catch: duplicate invoice numbers already paid/seen before, suspiciously
  round-number totals, and unusual price jumps versus this vendor's historical
  average. Use when the user asks to "check for fraud", "detect anomalies", or
  "flag suspicious" invoices.
  Do NOT use this as a replacement for three-way-match -- it is a *complement*
  catching different failure modes (duplication/fraud vs PO mismatch).
version: 1.0.0
license: MIT
allowed-tools: [Read]
metadata:
  author: rifqi-zaghlul
  tier: read-only
---

# anomaly-detection

## When to use
- After invoice-extraction, before approval-draft
- Whenever the user explicitly worries about duplicate billing or fraud

## When NOT to use
- For PO/qty/price line-item mismatches -- that's three-way-match's job

## Workflow
1. Run `scripts/anomaly.py <invoice_json>`
2. Script checks invoice_number against a log of previously seen invoices
   (`data/invoices/` directory acts as the "seen invoices" ledger in this MVP)
3. Returns a list of flags, each with a severity (LOW/MEDIUM/HIGH)

## Output format
```json
{
  "flags": [
    {
      "type": "DUPLICATE_INVOICE_NUMBER",
      "severity": "HIGH",
      "details": "Invoice number INV-3001 already exists in the ledger"
    }
  ]
}
```

## Anti-patterns to avoid
- Don't auto-reject based on a single LOW flag -- pass everything to
  approval-draft and let the human/approval logic decide
