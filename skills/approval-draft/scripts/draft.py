"""
approval-draft / scripts/draft.py

Synthesizes match + anomaly + compliance results into one recommendation.
This skill is DRAFT-ONLY tier (see Agent Skills whitepaper Section 4: the
Read/Draft/Act ladder) -- it never executes anything, only recommends.
"""
import json
import sys

REJECT_MATCH_STATUSES = {
    "QTY_EXCEEDS_DELIVERY", "QTY_EXCEEDS_PO", "PO_NOT_FOUND", "ITEM_MISMATCH",
}
HOLD_MATCH_STATUSES = {"PRICE_MISMATCH", "NO_PO_REFERENCE"}


def draft_recommendation(match_result: dict, anomaly_result: dict, compliance_result: dict) -> dict:
    flags = anomaly_result.get("flags", [])
    high_flags = [f for f in flags if f.get("severity") == "HIGH"]
    medium_flags = [f for f in flags if f.get("severity") == "MEDIUM"]

    match_status = match_result.get("status")

    # REJECT conditions
    if high_flags:
        f = high_flags[0]
        return _build("REJECT", f"{f['type']}: {f['details']}")
    if match_status in REJECT_MATCH_STATUSES:
        return _build("REJECT", match_result.get("details", f"Match status: {match_status}"))

    # HOLD_FOR_REVIEW conditions
    if medium_flags:
        f = medium_flags[0]
        return _build("HOLD_FOR_REVIEW", f"{f['type']}: {f['details']}")
    if match_status in HOLD_MATCH_STATUSES:
        return _build("HOLD_FOR_REVIEW", match_result.get("details", f"Match status: {match_status}"))
    if not compliance_result.get("passed", True):
        issues = "; ".join(compliance_result.get("issues", []))
        return _build("HOLD_FOR_REVIEW", f"Compliance issue(s): {issues}")

    # APPROVE
    low_flags = [f for f in flags if f.get("severity") == "LOW"]
    note = f" (note: {low_flags[0]['details']})" if low_flags else ""
    return _build("APPROVE", f"Invoice matches PO and delivery note, passes compliance checks{note}")


def _build(recommendation: str, reason: str) -> dict:
    return {
        "recommendation": recommendation,
        "reason": reason,
        "requires_human_signoff": True,
    }


def main():
    if len(sys.argv) < 4:
        print(json.dumps({
            "error": "usage: draft.py <match_result_json> <anomaly_result_json> <compliance_result_json>"
        }))
        sys.exit(1)

    match_result = json.loads(sys.argv[1])
    anomaly_result = json.loads(sys.argv[2])
    compliance_result = json.loads(sys.argv[3])

    result = draft_recommendation(match_result, anomaly_result, compliance_result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
