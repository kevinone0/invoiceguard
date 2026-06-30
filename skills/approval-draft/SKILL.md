---
name: approval-draft
description: |
  Synthesizes the outputs of three-way-match, anomaly-detection, and
  compliance-check into a single human-readable approval recommendation
  (APPROVE / HOLD_FOR_REVIEW / REJECT) with clear reasoning. Use as the final
  step after the other three checks have run on an invoice.
  Do NOT use this skill to actually pay or send anything -- it only drafts a
  recommendation for a human to review and act on. This skill is draft-only:
  it never executes a state-changing action.
version: 1.0.0
license: MIT
allowed-tools: [Read]
metadata:
  author: rifqi-zaghlul
  tier: draft-only
---

# approval-draft

## When to use
- After three-way-match, anomaly-detection, and compliance-check have all run
  on the same invoice

## When NOT to use
- As a substitute for human approval -- this skill never auto-approves or
  auto-rejects a real payment. It is explicitly draft-only.

## Workflow
1. Run `scripts/draft.py` with the three prior results as input
2. Decision rule:
   - Any HIGH severity anomaly flag, or match status in
     {QTY_EXCEEDS_DELIVERY, QTY_EXCEEDS_PO, PO_NOT_FOUND, ITEM_MISMATCH}
     → recommendation = REJECT
   - Any MEDIUM anomaly flag, PRICE_MISMATCH, or failed compliance check
     → recommendation = HOLD_FOR_REVIEW
   - Otherwise → recommendation = APPROVE
3. Output includes a plain-language reason a finance staffer can read in
   under 10 seconds

## Output format
```json
{
  "recommendation": "REJECT",
  "reason": "Duplicate invoice number INV-3001 detected; this invoice has already been processed.",
  "requires_human_signoff": true
}
```

## Anti-patterns to avoid
- Never set `requires_human_signoff: false` -- every recommendation from this
  skill still needs a human to click "approve" in the finance system
