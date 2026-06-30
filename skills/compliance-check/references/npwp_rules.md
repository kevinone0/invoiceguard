# NPWP & Indonesian Tax Compliance Reference

This file is loaded only when `compliance-check` is triggered (progressive
disclosure, Level 3) -- it is NOT loaded into the agent's context on every
turn, only when this specific skill fires.

## NPWP format
Standard format: `XX.XXX.XXX.X-XXX.XXX` (15 digits total, formatted with
periods and a dash).

Example valid: `01.234.567.8-901.000`
Example invalid: `123456` (missing formatting, wrong digit count)

## Common compliance issues to flag
- NPWP missing or malformed
- NPWP on invoice doesn't match the vendor master record (possible identity
  fraud or vendor switched bank/tax details without notifying finance)
- Vendor not found in vendor master at all (new/unapproved vendor -- should
  route to procurement onboarding before payment, not straight to approval)

## Out of scope for this skill
- PPN (VAT) rate calculation -- planned for a future `tax-calculation` skill
- E-Faktur Pajak number validation -- planned for a future iteration
