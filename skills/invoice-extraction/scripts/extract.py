"""
invoice-extraction / scripts/extract.py

Deterministic parser for InvoiceGuard's plain-text invoice format.
In production this would be swapped for an OCR/PDF pipeline (e.g. pdfplumber),
but the output contract (structured JSON) stays identical -- this is the point
of putting deterministic work in scripts/ rather than asking the LLM to do it
at runtime (see Agent Skills whitepaper, Section 2: "Scripts").
"""
import json
import re
import sys
from pathlib import Path

FIELD_PATTERNS = {
    "invoice_number": r"No\.?\s*Invoice:\s*(.+)",
    "date": r"Tanggal:\s*(.+)",
    "vendor_name": r"Vendor:\s*(.+)",
    "npwp": r"NPWP:\s*(.+)",
    "po_reference": r"PO Reference:\s*(.+)",
    "item": r"Item:\s*(.+)",
    "qty": r"Qty:\s*(\d+)",
    "unit_price": r"Harga Satuan:\s*(\d+)",
    "total": r"Total:\s*(\d+)",
}

NUMERIC_FIELDS = {"qty", "unit_price", "total"}


def extract_invoice(raw_text: str) -> dict:
    result = {}
    for field, pattern in FIELD_PATTERNS.items():
        match = re.search(pattern, raw_text)
        if match:
            value = match.group(1).strip()
            result[field] = int(value) if field in NUMERIC_FIELDS else value
        else:
            result[field] = None
    return result


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: extract.py <invoice_file>"}))
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(json.dumps({"error": f"file not found: {path}"}))
        sys.exit(1)

    raw_text = path.read_text(encoding="utf-8")
    parsed = extract_invoice(raw_text)
    print(json.dumps(parsed, indent=2))
    return parsed


if __name__ == "__main__":
    main()
