#!/usr/bin/env python3
"""llm-prompt-regression-suite — main pipeline (offline, deterministic).

Compares recorded baseline outputs against new outputs for a golden prompt
set and reports pass/fail with diffs. It does NOT call any live LLM, API,
or network service. All comparison is local and deterministic (difflib).

Usage:
    python scripts/main_pipeline.py --input sample_data/sample_input.json
    python scripts/main_pipeline.py --input sample_data/sample_input.json \
        --threshold 0.85 --json-out out/report.json --md-out out/report.md
"""
from __future__ import annotations

import argparse
import difflib
import json
import math
import sys
from pathlib import Path
from typing import Any


def similarity(a: str, b: str) -> float:
    """Deterministic similarity ratio in [0, 1] via difflib."""
    return difflib.SequenceMatcher(None, a, b).ratio()


def diff_lines(baseline: str, new: str) -> list[str]:
    """Unified diff lines between baseline and new output."""
    return list(
        difflib.unified_diff(
            baseline.splitlines(),
            new.splitlines(),
            fromfile="baseline",
            tofile="new",
            lineterm="",
        )
    )


def _coerce_text(value: Any, field: str, case_id: str) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    raise ValueError(f"case '{case_id}' field '{field}' must be a string")


def evaluate_case(case: dict[str, Any], threshold: float) -> dict[str, Any]:
    """Evaluate a single prompt case against its recorded baseline."""
    if not isinstance(case, dict):
        raise ValueError("each case entry must be a JSON object")
    case_id = str(case.get("id", "?"))
    baseline = _coerce_text(case.get("baseline_output", ""), "baseline_output", case_id)
    new = _coerce_text(case.get("new_output", ""), "new_output", case_id)
    if baseline == new:
        status, kind = "PASS", "exact-match"
        score = 1.0
    else:
        score = similarity(baseline, new)
        if score >= threshold:
            status, kind = "PASS", "drift-within-tolerance"
        else:
            status, kind = "FAIL", "drift"
    return {
        "id": case_id,
        "name": str(case.get("name", "?")),
        "status": status,
        "match_kind": kind,
        "similarity": round(score, 4),
        "threshold": threshold,
        "diff": diff_lines(baseline, new) if baseline != new else [],
    }


def run_suite(data: dict[str, Any], threshold: float | None = None) -> dict[str, Any]:
    """Validate input payload and evaluate all cases."""
    if not isinstance(data, dict):
        raise ValueError("input root must be a JSON object")
    meta = data.get("meta", {})
    if not isinstance(meta, dict):
        raise ValueError("'meta' must be a JSON object when provided")

    effective_threshold = threshold if threshold is not None else meta.get("threshold", 0.85)
    if (
        isinstance(effective_threshold, bool)
        or not isinstance(effective_threshold, (int, float))
        or not math.isfinite(effective_threshold)
        or not 0.0 <= effective_threshold <= 1.0
    ):
        raise ValueError("threshold must be a finite number between 0.0 and 1.0")

    cases = data.get("cases", [])
    if not isinstance(cases, list) or not cases:
        raise ValueError("no cases found in input file")

    results = [evaluate_case(c, float(effective_threshold)) for c in cases]
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = len(results) - passed
    overall = "PASS" if failed == 0 else "FAIL"

    return {
        "suite": str(meta.get("suite_name", "llm-prompt-regression-suite")),
        "threshold": float(effective_threshold),
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "overall": overall,
        "results": results,
    }


def render_markdown(report: dict[str, Any]) -> str:
    """Render regression report as Markdown with unified diffs for changed cases."""
    lines = [
        "# Prompt Regression Report",
        "",
        f"Overall: **{report['overall']}** — "
        f"{report['passed']}/{report['total']} passed, "
        f"{report['failed']} failed "
        f"(threshold {report['threshold']})",
        "",
        "| Case | Name | Status | Match | Similarity |",
        "|------|------|--------|-------|------------|",
    ]
    for r in report["results"]:
        safe_id = str(r["id"]).replace("|", "\\|")
        safe_name = str(r["name"]).replace("|", "\\|")
        lines.append(
            f"| {safe_id} | {safe_name} | {r['status']} | {r['match_kind']} "
            f"| {r['similarity']:.4f} |"
        )
    lines.append("")
    for r in report["results"]:
        if r["diff"]:
            lines.append(f"## {r['id']} — {r['name']} ({r['status']})")
            lines.append("")
            lines.append("```diff")
            lines.extend(r["diff"])
            lines.append("```")
            lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Run golden prompt regression comparison (offline, deterministic)."
    )
    parser.add_argument("--input", required=True, help="Path to sample_input.json")
    parser.add_argument(
        "--threshold",
        type=float,
        default=None,
        help="Similarity threshold for PASS (defaults to meta.threshold or 0.85)",
    )
    parser.add_argument("--json-out", default=None, help="Optional JSON report path")
    parser.add_argument("--md-out", default=None, help="Optional Markdown report path")
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"error: input file not found: {input_path}", file=sys.stderr)
        return 2

    try:
        data = json.loads(input_path.read_text(encoding="utf-8"))
        report = run_suite(data, threshold=args.threshold)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json_out:
        out_json = Path(args.json_out)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if args.md_out:
        out_md = Path(args.md_out)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(render_markdown(report), encoding="utf-8")

    print(render_markdown(report))
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
