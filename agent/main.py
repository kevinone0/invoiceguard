"""
agent/main.py

InvoiceGuard agent orchestrator.

This is the "agent loop": for a given invoice, it loads only the skills it
needs (invoice-extraction -> three-way-match + anomaly-detection +
compliance-check -> approval-draft), running each skill's deterministic
script and printing a human-readable report at the end.

In a full Google ADK deployment, this orchestration loop + the routing logic
in skill_loader.py would be replaced by the LLM itself reading skill metadata
and deciding what to call -- this file demonstrates the same architecture in
a way that's runnable without any external API key, for grading/demo purposes.

Usage:
    python agent/main.py --invoice data/invoices/inv_001.txt
    python agent/main.py --all          # run the whole pipeline on every sample invoice
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent.skill_loader import discover_skills, route  # noqa: E402


def _load_module(module_path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_pipeline(invoice_path: Path, skills) -> dict:
    skills_by_name = {s.name: s for s in skills}

    # --- Skill 1: invoice-extraction ---
    extraction_skill = skills_by_name["invoice-extraction"]
    extract_mod = _load_module(
        extraction_skill.script_path("extract.py"), "extract_mod"
    )
    invoice = extract_mod.extract_invoice(invoice_path.read_text(encoding="utf-8"))

    # --- Skill 2: three-way-match ---
    match_skill = skills_by_name["three-way-match"]
    match_mod = _load_module(match_skill.script_path("match.py"), "match_mod")
    match_result = match_mod.three_way_match(invoice)

    # --- Skill 3: anomaly-detection ---
    anomaly_skill = skills_by_name["anomaly-detection"]
    anomaly_mod = _load_module(anomaly_skill.script_path("anomaly.py"), "anomaly_mod")
    anomaly_result = anomaly_mod.detect_anomalies(invoice, source_path=invoice_path)

    # --- Skill 4: compliance-check ---
    compliance_skill = skills_by_name["compliance-check"]
    compliance_mod = _load_module(
        compliance_skill.script_path("compliance.py"), "compliance_mod"
    )
    compliance_result = compliance_mod.compliance_check(invoice)

    # --- Skill 5: approval-draft ---
    draft_skill = skills_by_name["approval-draft"]
    draft_mod = _load_module(draft_skill.script_path("draft.py"), "draft_mod")
    recommendation = draft_mod.draft_recommendation(
        match_result, anomaly_result, compliance_result
    )

    return {
        "invoice_file": str(invoice_path),
        "extracted_invoice": invoice,
        "three_way_match": match_result,
        "anomaly_detection": anomaly_result,
        "compliance_check": compliance_result,
        "recommendation": recommendation,
    }


def print_report(result: dict):
    inv = result["extracted_invoice"]
    rec = result["recommendation"]
    icon = {"APPROVE": "[OK]", "HOLD_FOR_REVIEW": "[HOLD]", "REJECT": "[REJECT]"}.get(
        rec["recommendation"], ""
    )
    print("=" * 70)
    print(f"Invoice file : {result['invoice_file']}")
    print(f"Invoice No.  : {inv.get('invoice_number')}")
    print(f"Vendor       : {inv.get('vendor_name')}")
    print(f"PO Reference : {inv.get('po_reference')}")
    print(f"Item / Qty   : {inv.get('item')} x {inv.get('qty')}")
    print(f"Total        : Rp {inv.get('total'):,}" if inv.get("total") else "Total        : -")
    print("-" * 70)
    print(f"3-Way Match  : {result['three_way_match']['status']}")
    print(f"Anomaly Flags: {result['anomaly_detection']['flag_count']}")
    for f in result["anomaly_detection"]["flags"]:
        print(f"   - [{f['severity']}] {f['type']}: {f['details']}")
    print(f"Compliance   : {'PASS' if result['compliance_check']['passed'] else 'FAIL'}")
    for issue in result["compliance_check"]["issues"]:
        print(f"   - {issue}")
    print("-" * 70)
    print(f"{icon} RECOMMENDATION: {rec['recommendation']}")
    print(f"Reason: {rec['reason']}")
    print(f"(requires human sign-off: {rec['requires_human_signoff']})")
    print("=" * 70)
    print()


def main():
    parser = argparse.ArgumentParser(description="InvoiceGuard agent")
    parser.add_argument("--invoice", type=str, help="Path to a single invoice .txt file")
    parser.add_argument("--all", action="store_true", help="Run on all sample invoices")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of a report")
    args = parser.parse_args()

    skills = discover_skills()
    print(f"Agent loaded {len(skills)} skill(s) (metadata only, progressive disclosure):")
    for s in skills:
        print(f"  - {s.name}  [{s.tier}]")
    print()

    invoice_paths = []
    if args.all:
        invoice_paths = sorted((PROJECT_ROOT / "data" / "invoices").glob("*.txt"))
    elif args.invoice:
        invoice_paths = [Path(args.invoice)]
    else:
        parser.print_help()
        sys.exit(1)

    results = []
    for path in invoice_paths:
        result = run_pipeline(path, skills)
        results.append(result)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print_report(result)

    return results


if __name__ == "__main__":
    main()
