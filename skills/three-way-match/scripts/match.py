"""
three-way-match / scripts/match.py

Cross-checks an extracted invoice dict against PO + Delivery Note records.
Data access goes through mcp_server/sheets_mcp_stub.py, which simulates an
MCP tool call to a Google Sheets-backed PO/delivery database (see Section 7
of the Agent Skills whitepaper: "Skill vs. MCP -- skills are about know-how,
MCP is about reach").
"""
import json
import sys
from pathlib import Path

# allow importing the MCP stub from the project root
sys.path.append(str(Path(__file__).resolve().parents[3]))
from mcp_server.sheets_mcp_stub import get_po, get_delivery  # noqa: E402

PRICE_TOLERANCE_PCT = 2.0  # tolerate up to 2% price variance (rounding, fx, etc.)


def three_way_match(invoice: dict) -> dict:
    po_number = invoice.get("po_reference")
    if not po_number:
        return {"status": "NO_PO_REFERENCE", "details": "Invoice has no PO reference"}

    po = get_po(po_number)
    if po is None:
        return {"status": "PO_NOT_FOUND", "po_number": po_number,
                 "details": f"No PO found with number {po_number}"}

    delivery = get_delivery(po_number)

    invoiced_qty = invoice.get("qty") or 0
    invoiced_price = invoice.get("unit_price") or 0
    po_qty = int(po["qty"])
    po_price = int(po["unit_price"])
    received_qty = int(delivery["qty_received"]) if delivery else 0

    # 1. Item name sanity check (loose match, case-insensitive substring)
    if invoice.get("item") and po["item"].lower() not in invoice["item"].lower() \
            and invoice["item"].lower() not in po["item"].lower():
        return {
            "status": "ITEM_MISMATCH",
            "po_number": po_number,
            "po_item": po["item"],
            "invoiced_item": invoice.get("item"),
            "details": "Item description on invoice does not match PO item",
        }

    # 2. Quantity vs delivery received (can't bill more than what arrived)
    if invoiced_qty > received_qty:
        return {
            "status": "QTY_EXCEEDS_DELIVERY",
            "po_number": po_number,
            "invoiced_qty": invoiced_qty,
            "qty_received": received_qty,
            "details": f"Invoice bills {invoiced_qty} units but only {received_qty} were received",
        }

    # 3. Quantity vs PO (can't bill more than what was ordered)
    if invoiced_qty > po_qty:
        return {
            "status": "QTY_EXCEEDS_PO",
            "po_number": po_number,
            "invoiced_qty": invoiced_qty,
            "po_qty": po_qty,
            "details": f"Invoice bills {invoiced_qty} units but PO only ordered {po_qty}",
        }

    # 4. Price vs PO price (with tolerance)
    if po_price > 0:
        delta_pct = round(((invoiced_price - po_price) / po_price) * 100, 1)
        if abs(delta_pct) > PRICE_TOLERANCE_PCT:
            return {
                "status": "PRICE_MISMATCH",
                "po_number": po_number,
                "expected_unit_price": po_price,
                "invoiced_unit_price": invoiced_price,
                "delta_pct": delta_pct,
                "details": f"Invoiced price is {delta_pct}% off the PO price",
            }

    return {
        "status": "MATCH",
        "po_number": po_number,
        "invoiced_qty": invoiced_qty,
        "qty_received": received_qty,
        "po_qty": po_qty,
        "invoiced_unit_price": invoiced_price,
        "po_unit_price": po_price,
        "details": "Invoice matches PO and delivery note within tolerance",
    }


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: match.py <invoice_json_string_or_file>"}))
        sys.exit(1)

    arg = sys.argv[1]
    path = Path(arg)
    invoice = json.loads(path.read_text()) if path.exists() else json.loads(arg)

    result = three_way_match(invoice)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
