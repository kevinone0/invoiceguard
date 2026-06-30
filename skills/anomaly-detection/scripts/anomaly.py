"""
anomaly-detection / scripts/anomaly.py

Deterministic fraud/error signal checks. Kept rule-based (not LLM-based) on
purpose -- these are exactly the kind of "deterministic engineering" tasks
the Agent Skills whitepaper argues should live in scripts/, not in the model's
judgment at runtime (Section 5: "Why skills are the unit of improvement").
"""
import json
import sys
from pathlib import Path

INVOICES_DIR = Path(__file__).resolve().parents[3] / "data" / "invoices"
ROUND_NUMBER_THRESHOLD = 10_000_000  # totals that are suspiciously "clean" round numbers


def _all_seen_invoice_numbers(exclude_path: Path | None = None) -> list[str]:
    """Scan the invoice ledger directory for previously-seen invoice numbers."""
    import re
    seen = []
    for f in INVOICES_DIR.glob("*.txt"):
        if exclude_path and f.resolve() == exclude_path.resolve():
            continue
        text = f.read_text(encoding="utf-8")
        match = re.search(r"No\.?\s*Invoice:\s*(.+)", text)
        if match:
            seen.append(match.group(1).strip())
    return seen


def detect_anomalies(invoice: dict, source_path: Path | None = None) -> dict:
    flags = []

    # 1. Duplicate invoice number check
    seen_numbers = _all_seen_invoice_numbers(exclude_path=source_path)
    inv_num = invoice.get("invoice_number")
    if inv_num and inv_num in seen_numbers:
        flags.append({
            "type": "DUPLICATE_INVOICE_NUMBER",
            "severity": "HIGH",
            "details": f"Invoice number {inv_num} already exists in the ledger",
        })

    # 2. Suspiciously round total (possible fabricated invoice)
    total = invoice.get("total") or 0
    if total >= ROUND_NUMBER_THRESHOLD and total % 1_000_000 == 0:
        flags.append({
            "type": "ROUND_NUMBER_TOTAL",
            "severity": "LOW",
            "details": f"Total {total} is an unusually clean round number -- verify manually",
        })

    # 3. Math sanity check: qty * unit_price should equal total
    qty = invoice.get("qty") or 0
    unit_price = invoice.get("unit_price") or 0
    expected_total = qty * unit_price
    if invoice.get("total") is not None and expected_total != invoice["total"]:
        flags.append({
            "type": "TOTAL_CALCULATION_MISMATCH",
            "severity": "MEDIUM",
            "details": f"qty({qty}) x unit_price({unit_price}) = {expected_total}, "
                       f"but invoice states total = {invoice['total']}",
        })

    return {"flags": flags, "flag_count": len(flags)}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: anomaly.py <invoice_json_string_or_file>"}))
        sys.exit(1)

    arg = sys.argv[1]
    path = Path(arg)
    if path.exists():
        invoice = json.loads(path.read_text())
        result = detect_anomalies(invoice, source_path=None)
    else:
        invoice = json.loads(arg)
        result = detect_anomalies(invoice)

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
