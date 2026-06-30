---
name: compliance-check
description: |
  Validates Indonesian tax-compliance fields on an invoice: NPWP format
  (XX.XXX.XXX.X-XXX.XXX), vendor existence in the vendor master, and bank
  account match. Use when the user asks to "check compliance", "validate tax
  ID", or "verify vendor" on an invoice.
  Do NOT use for price/quantity validation -- that is three-way-match's job.
version: 1.0.0
license: MIT
allowed-tools: [Read]
metadata:
  author: rifqi-zaghlul
  tier: read-only
---

# compliance-check

## When to use
- After invoice-extraction, to validate tax/vendor-identity fields

## When NOT to use
- For PO/qty/price checks (use three-way-match)

## Workflow
1. Run `scripts/compliance.py <invoice_json>`
2. Script validates NPWP format via regex
3. Script looks up vendor_name against `data/vendors.csv` (simulated MCP call)
4. Returns pass/fail per check

## Output format
```json
{
  "npwp_valid_format": false,
  "vendor_found_in_master": true,
  "issues": ["NPWP format invalid: expected XX.XXX.XXX.X-XXX.XXX, got '123456'"]
}
```

## Anti-patterns to avoid
- Don't reject the invoice yourself -- return issues and let approval-draft
  decide tier and routing
