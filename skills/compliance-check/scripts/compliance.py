"""
compliance-check / scripts/compliance.py

Validates NPWP format and vendor-master lookup.
"""
import json
import re
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))
from mcp_server.sheets_mcp_stub import get_vendor_by_name  # noqa: E402

NPWP_PATTERN = r"^\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}$"


def compliance_check(invoice: dict) -> dict:
    issues = []

    npwp = invoice.get("npwp") or ""
    npwp_valid = bool(re.match(NPWP_PATTERN, npwp))
    if not npwp_valid:
        issues.append(
            f"NPWP format invalid: expected XX.XXX.XXX.X-XXX.XXX, got '{npwp}'"
        )

    vendor_name = invoice.get("vendor_name") or ""
    vendor_row = get_vendor_by_name(vendor_name)
    vendor_found = vendor_row is not None
    if not vendor_found:
        issues.append(f"Vendor '{vendor_name}' not found in vendor master")
    elif vendor_row["npwp"] != npwp:
        issues.append(
            f"NPWP on invoice ({npwp}) does not match vendor master record "
            f"({vendor_row['npwp']})"
        )

    return {
        "npwp_valid_format": npwp_valid,
        "vendor_found_in_master": vendor_found,
        "issues": issues,
        "passed": len(issues) == 0,
    }


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: compliance.py <invoice_json_string_or_file>"}))
        sys.exit(1)

    arg = sys.argv[1]
    path = Path(arg)
    invoice = json.loads(path.read_text()) if path.exists() else json.loads(arg)

    result = compliance_check(invoice)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
