"""
mcp_server/sheets_mcp_stub.py

Simulates an MCP (Model Context Protocol) tool that, in production, would be
a real MCP server connected to Google Sheets (or a database) holding PO,
delivery note, and vendor master data -- see Section 7 of the Agent Skills
whitepaper: "Skill vs. MCP: these do not compete, they compose. MCP is about
reach; Skills are about know-how."

For this MVP/demo, "reach" is simulated by reading local CSV files instead of
making a real Google Sheets API call. The function signatures below are
exactly what a real MCP tool call would look like, so swapping in a real MCP
server later only requires changing the implementation, not the calling code
in skills/*/scripts/*.py.

To go from stub -> real MCP server:
  1. Stand up an MCP server exposing get_po / get_delivery / get_vendor_by_name
     as tools (e.g. via Google Sheets API + a small FastMCP wrapper)
  2. Register it in the agent config:
        mcp_servers: [{"type": "url", "url": "<your-mcp-server-url>", "name": "sheets-mcp"}]
  3. Replace the imports in skills/*/scripts/*.py with actual MCP tool calls
"""
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _read_csv(filename: str) -> list[dict]:
    path = DATA_DIR / filename
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def get_po(po_number: str) -> dict | None:
    """Simulated MCP tool: fetch a single PO row by po_number."""
    rows = _read_csv("po.csv")
    for row in rows:
        if row["po_number"] == po_number:
            return row
    return None


def get_delivery(po_number: str) -> dict | None:
    """Simulated MCP tool: fetch the delivery note row linked to a po_number."""
    rows = _read_csv("delivery.csv")
    for row in rows:
        if row["po_number"] == po_number:
            return row
    return None


def get_vendor_by_name(vendor_name: str) -> dict | None:
    """Simulated MCP tool: fetch vendor master row by vendor_name."""
    rows = _read_csv("vendors.csv")
    for row in rows:
        if row["vendor_name"].strip().lower() == vendor_name.strip().lower():
            return row
    return None


if __name__ == "__main__":
    # quick manual smoke test
    print("PO-1001 ->", get_po("PO-1001"))
    print("Delivery for PO-1003 ->", get_delivery("PO-1003"))
    print("Vendor 'PT Mitra Komputama' ->", get_vendor_by_name("PT Mitra Komputama"))
