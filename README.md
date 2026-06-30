# InvoiceGuard 🛡️
### AI Agent for Invoice Validation & 3-Way Match Reconciliation
**Track: Agents for Business — Kaggle AI Agents Capstone (Coding Camp 2026 / DBS Foundation)**

## Problem
Finance teams at small/medium businesses lose money to duplicate invoices, price
mismatches against Purchase Orders (PO), and manual reconciliation errors. Checking
Invoice ↔ PO ↔ Delivery Note by hand is slow and error-prone.

## Solution
A single general-purpose agent equipped with **Agent Skills** (the open
`agentskills.io` standard: a folder with `SKILL.md` + `scripts/` + `references/`)
that handles the full invoice lifecycle:

1. **invoice-extraction** — parses raw invoice text/PDF into structured JSON
2. **three-way-match** — cross-checks Invoice vs PO vs Delivery Note
3. **anomaly-detection** — flags price spikes, duplicate invoice numbers, round-trip fraud patterns
4. **compliance-check** — validates tax ID / PPN format and invoice numbering rules
5. **approval-draft** — produces a human-reviewable approve/reject recommendation with reasoning

Instead of one giant system prompt (context rot) or five separate sub-agents
(operational overhead), **one agent loads only the skill it needs, on demand**
— following the progressive disclosure pattern described in Anthropic/Google's
Agent Skills whitepaper.

## Architecture

```
User (finance staff, CLI or chat)
        │
        ▼
  Agent Orchestrator (agent/main.py)
        │  reads skill metadata (~name+description) at startup
        │  routes to matching skill body on demand
        ▼
  Skills Library (skills/*)
        │  each skill calls its own scripts/ for deterministic logic
        ▼
  MCP Server stub (mcp_server/sheets_mcp_stub.py)
        │  simulates fetching PO / vendor data from Google Sheets
        ▼
  Data layer (data/*.csv — PO, delivery notes, vendor master)
```

## Why Agent Skills here (not multi-agent)
All 5 tasks operate on the *same* invoice object and share the *same* data layer.
There's no need for separate sub-agents with different access/security postures —
this is exactly the case the whitepaper describes where "one agent, N skills"
beats "N sub-agents, N deployments."

## Security
- No API keys committed (see `.env.example`)
- Read-only tier: `invoice-extraction`, `three-way-match`, `anomaly-detection`, `compliance-check`
- Draft-only tier (human review required before action): `approval-draft`
- No tier in this MVP is "action-allowed" (i.e., nothing auto-pays or auto-emails) — by design, for safety

## Run the demo
```bash
pip install -r requirements.txt
python agent/main.py --invoice data/invoices/inv_001.txt
```

## Evaluation
See `evals/eval_cases.json` for 3 JSON eval cases per skill (Evaluation-Driven
Development pattern: input → expected tool calls → expected output → rubric).
Run: `python evals/run_evals.py`

## Project structure
```
invoiceguard/
├── agent/
│   ├── main.py            # orchestrator + skill router (the "agent")
│   └── skill_loader.py    # progressive-disclosure skill loader
├── skills/
│   ├── invoice-extraction/
│   ├── three-way-match/
│   ├── anomaly-detection/
│   ├── compliance-check/
│   └── approval-draft/
├── mcp_server/
│   └── sheets_mcp_stub.py # simulated MCP tool for Google Sheets PO data
├── data/
│   ├── po.csv, delivery.csv, vendors.csv
│   └── invoices/*.txt
├── evals/
│   ├── eval_cases.json
│   └── run_evals.py
└── requirements.txt
```

## Author
Rifqi Zaghlul Musyaffa
