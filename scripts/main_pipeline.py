#!/usr/bin/env python3
"""llm-prompt-regression-suite — main pipeline (offline, deterministic).

Compares recorded baseline outputs against new outputs for a golden prompt
set and reports pass/fail with diffs. It does NOT call any live LLM, API,
or network service. All comparison is local and deterministic (difflib).

Usage:
    python3 scripts/main_pipeline.py --input sample_data/sample_input.json
    python3 scripts/main_pipeline.py --input sample_data/sample_input.json \
        --threshold 0.85 --json-out /tmp/report.json --md-out /tmp/report.md
"""
import argparse
import difflib
import json
import sys
from pathlib import Path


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


def evaluate_case(case: dict, threshold: float) -> dict:
    baseline = case.get("baseline_output", "")
    new = case.get("new_output", "")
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
        "id": case.get("id", "?"),
        "name": case.get("name", "?"),
        "status": status,
        "match_kind": kind,
        "similarity": round(score, 4),
        "threshold": threshold,
        "diff": diff_lines(baseline, new) if baseline != new else [],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run golden prompt regression comparison (offline, deterministic)."
    )
    parser.add_argument("--input", required=True, help="Path to sample_input.json")
    parser.add_argument("--threshold", type=float, default=0.85,
                        help="Similarity threshold for PASS (default 0.85)")
    parser.add_argument("--json-out", default=None, help="Optional JSON report path")
    parser.add_argument("--md-out", default=None, help="Optional Markdown report path")
    args = parser.parse_args()

    if not 0.0 <= args.threshold <= 1.0:
        print("error: --threshold must be between 0.0 and 1.0", file=sys.stderr)
        return 2

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"error: input file not found: {input_path}", file=sys.stderr)
        return 2

    data = json.loads(input_path.read_text(encoding="utf-8"))
    cases = data.get("cases", [])
    if not cases:
        print("error: no cases found in input file", file=sys.stderr)
        return 2

    results = [evaluate_case(c, args.threshold) for c in cases]
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = len(results) - passed
    overall = "PASS" if failed == 0 else "FAIL"

    report = {
        "suite": data.get("meta", {}).get("suite_name", "llm-prompt-regression-suite"),
        "threshold": args.threshold,
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "overall": overall,
        "results": results,
    }

    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )
    if args.md_out:
        Path(args.md_out).write_text(render_markdown(report), encoding="utf-8")

    print(render_markdown(report))
    return 0 if failed == 0 else 1


def render_markdown(report: dict) -> str:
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
        lines.append(
            f"| {r['id']} | {r['name']} | {r['status']} | {r['match_kind']} "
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


if __name__ == "__main__":
    raise SystemExit(main())
