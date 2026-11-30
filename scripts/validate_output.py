#!/usr/bin/env python3
"""llm-prompt-regression-suite — output validator.

Validates a JSON report produced by scripts/main_pipeline.py:
schema, pass/fail counts consistent with the per-case results, every case
has a status and a similarity in [0, 1], and no invalid types.

Usage:
    python scripts/main_pipeline.py --input sample_data/sample_input.json --json-out out/report.json
    python scripts/validate_output.py --report out/report.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

REQUIRED_TOP = {"suite", "threshold", "total", "passed", "failed", "overall", "results"}
REQUIRED_CASE = {"id", "name", "status", "match_kind", "similarity", "threshold", "diff"}


def _is_valid_unit_float(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
        and 0.0 <= value <= 1.0
    )


def validate_report(report: dict[str, Any]) -> list[str]:
    """Return a list of schema and consistency errors (empty when valid)."""
    errors: list[str] = []

    missing = REQUIRED_TOP - set(report)
    if missing:
        errors.append(f"missing top-level keys: {sorted(missing)}")

    results = report.get("results", [])
    if not isinstance(results, list):
        errors.append("'results' must be a list")
        results = []

    for i, case in enumerate(results):
        if not isinstance(case, dict):
            errors.append(f"results[{i}] is not an object")
            continue
        missing_case = REQUIRED_CASE - set(case)
        if missing_case:
            errors.append(f"results[{i}] missing keys: {sorted(missing_case)}")
        if case.get("status") not in ("PASS", "FAIL"):
            errors.append(f"results[{i}] invalid status: {case.get('status')!r}")
        sim = case.get("similarity")
        if not _is_valid_unit_float(sim):
            errors.append(f"results[{i}] similarity out of range: {sim!r}")
        if case.get("status") == "PASS" and case.get("match_kind") == "exact-match":
            if isinstance(sim, bool) or sim != 1.0:
                errors.append(f"results[{i}] exact-match must have similarity 1.0")

    counted_pass = sum(1 for c in results if isinstance(c, dict) and c.get("status") == "PASS")
    counted_fail = sum(1 for c in results if isinstance(c, dict) and c.get("status") == "FAIL")
    if report.get("total") != len(results):
        errors.append(f"total {report.get('total')} != len(results) {len(results)}")
    if report.get("passed") != counted_pass:
        errors.append(f"passed {report.get('passed')} != counted {counted_pass}")
    if report.get("failed") != counted_fail:
        errors.append(f"failed {report.get('failed')} != counted {counted_fail}")
    expected_overall = "PASS" if counted_fail == 0 else "FAIL"
    if report.get("overall") != expected_overall:
        errors.append(f"overall {report.get('overall')!r} != expected {expected_overall!r}")
    if not _is_valid_unit_float(report.get("threshold")):
        errors.append(f"threshold out of range: {report.get('threshold')!r}")

    return errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Validate a regression report JSON.")
    parser.add_argument("--report", required=True, help="Path to pipeline JSON report")
    args = parser.parse_args(argv)

    path = Path(args.report)
    if not path.exists():
        print(f"error: report file not found: {path}", file=sys.stderr)
        return 2

    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON: {exc}", file=sys.stderr)
        return 2

    if not isinstance(report, dict):
        print("error: report root must be a JSON object", file=sys.stderr)
        return 2

    errors = validate_report(report)
    if errors:
        print(f"VALIDATION FAILED: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1

    results = report["results"]
    counted_pass = report["passed"]
    counted_fail = report["failed"]
    print(
        f"VALIDATION OK: {len(results)} cases, "
        f"{counted_pass} passed, {counted_fail} failed, 0 errors"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
