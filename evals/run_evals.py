"""
evals/run_evals.py

Eval-as-Unit-Test runner (see Agent Skills whitepaper, Table 1: The Evaluation
Toolkit). Runs every case in eval_cases.json against the actual skill scripts
and reports pass/fail per skill, mirroring what would run in CI on every push.

Usage:
    python evals/run_evals.py
Exit code is non-zero if any case fails (so this can gate a CI pipeline).
"""
import importlib.util
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

EVAL_FILE = PROJECT_ROOT / "evals" / "eval_cases.json"


def _load_module(module_path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_invoice_extraction_cases(cases) -> list[dict]:
    mod = _load_module(
        PROJECT_ROOT / "skills/invoice-extraction/scripts/extract.py", "extract_mod"
    )
    results = []
    for case in cases:
        if "input_file" in case:
            text = (PROJECT_ROOT / case["input_file"]).read_text(encoding="utf-8")
        else:
            text = case["input_text"]
        actual = mod.extract_invoice(text)
        passed = all(actual.get(k) == v for k, v in case["expected_output"].items())
        results.append({"case_id": case["case_id"], "passed": passed, "actual": actual})
    return results


def run_three_way_match_cases(cases) -> list[dict]:
    mod = _load_module(
        PROJECT_ROOT / "skills/three-way-match/scripts/match.py", "match_mod"
    )
    results = []
    for case in cases:
        actual = mod.three_way_match(case["input"])
        passed = actual.get("status") == case["expected_status"]
        results.append({"case_id": case["case_id"], "passed": passed, "actual": actual})
    return results


def run_anomaly_detection_cases(cases) -> list[dict]:
    mod = _load_module(
        PROJECT_ROOT / "skills/anomaly-detection/scripts/anomaly.py", "anomaly_mod"
    )
    results = []
    for case in cases:
        actual = mod.detect_anomalies(case["input"], source_path=None)
        if "expected_flag_count" in case:
            passed = actual["flag_count"] == case["expected_flag_count"]
        else:
            flag_types = [f["type"] for f in actual["flags"]]
            passed = case["expected_flag_type"] in flag_types
            if "expected_severity" in case and passed:
                sev = next(f["severity"] for f in actual["flags"] if f["type"] == case["expected_flag_type"])
                passed = sev == case["expected_severity"]
        results.append({"case_id": case["case_id"], "passed": passed, "actual": actual})
    return results


def run_compliance_check_cases(cases) -> list[dict]:
    mod = _load_module(
        PROJECT_ROOT / "skills/compliance-check/scripts/compliance.py", "compliance_mod"
    )
    results = []
    for case in cases:
        actual = mod.compliance_check(case["input"])
        passed = actual["passed"] == case["expected_passed"]
        results.append({"case_id": case["case_id"], "passed": passed, "actual": actual})
    return results


def run_approval_draft_cases(cases) -> list[dict]:
    mod = _load_module(
        PROJECT_ROOT / "skills/approval-draft/scripts/draft.py", "draft_mod"
    )
    results = []
    for case in cases:
        inp = case["input"]
        actual = mod.draft_recommendation(
            inp["match_result"], inp["anomaly_result"], inp["compliance_result"]
        )
        passed = actual["recommendation"] == case["expected_recommendation"]
        results.append({"case_id": case["case_id"], "passed": passed, "actual": actual})
    return results


RUNNERS = {
    "invoice-extraction": run_invoice_extraction_cases,
    "three-way-match": run_three_way_match_cases,
    "anomaly-detection": run_anomaly_detection_cases,
    "compliance-check": run_compliance_check_cases,
    "approval-draft": run_approval_draft_cases,
}


def main():
    eval_cases = json.loads(EVAL_FILE.read_text())
    total, total_passed = 0, 0
    any_failed = False

    for skill_name, cases in eval_cases.items():
        runner = RUNNERS.get(skill_name)
        if not runner:
            continue
        print(f"\n=== {skill_name} ({len(cases)} cases) ===")
        results = runner(cases)
        for r in results:
            total += 1
            status = "PASS" if r["passed"] else "FAIL"
            if r["passed"]:
                total_passed += 1
            else:
                any_failed = True
            print(f"  [{status}] {r['case_id']}")
            if not r["passed"]:
                print(f"         actual: {json.dumps(r['actual'])}")

    print(f"\n{'='*40}")
    print(f"TOTAL: {total_passed}/{total} eval cases passed")
    print(f"{'='*40}")

    sys.exit(1 if any_failed else 0)


if __name__ == "__main__":
    main()
