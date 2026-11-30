"""Unit tests for llm-prompt-regression-suite pipeline and validator."""

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import main_pipeline
import validate_output


def test_sample_input_produces_expected_counts(tmp_path: Path) -> None:
    json_out = tmp_path / "nested" / "report.json"
    md_out = tmp_path / "nested" / "report.md"
    exit_code = main_pipeline.main(
        [
            "--input",
            str(REPO_ROOT / "sample_data" / "sample_input.json"),
            "--json-out",
            str(json_out),
            "--md-out",
            str(md_out),
        ]
    )
    assert exit_code == 1  # 4 pass, 2 fail
    report = json.loads(json_out.read_text(encoding="utf-8"))
    assert report["total"] == 6
    assert report["passed"] == 4
    assert report["failed"] == 2
    assert report["overall"] == "FAIL"
    assert md_out.exists()
    assert validate_output.validate_report(report) == []
    assert validate_output.main(["--report", str(json_out)]) == 0


def test_exact_match_and_threshold_override() -> None:
    payload = {
        "meta": {"suite_name": "unit-test", "threshold": 0.99},
        "cases": [
            {"id": "1", "name": "exact", "baseline_output": "hello", "new_output": "hello"},
        ],
    }
    report = main_pipeline.run_suite(payload)
    assert report["overall"] == "PASS"
    assert report["threshold"] == 0.99
    assert report["results"][0]["match_kind"] == "exact-match"


def test_rejects_invalid_threshold_and_non_string_output() -> None:
    with pytest.raises(ValueError, match="threshold"):
        main_pipeline.run_suite({"cases": [{"id": "1"}]}, threshold=1.5)

    with pytest.raises(ValueError, match="must be a string"):
        main_pipeline.run_suite(
            {"cases": [{"id": "1", "baseline_output": 123, "new_output": "ok"}]}
        )


def test_validator_rejects_boolean_similarity_and_bad_threshold() -> None:
    bad_report = {
        "suite": "s",
        "threshold": "0.85",
        "total": 1,
        "passed": 1,
        "failed": 0,
        "overall": "PASS",
        "results": [
            {
                "id": "1",
                "name": "n",
                "status": "PASS",
                "match_kind": "exact-match",
                "similarity": True,
                "threshold": 0.85,
                "diff": [],
            }
        ],
    }
    errors = validate_output.validate_report(bad_report)
    assert any("similarity out of range" in e for e in errors)
    assert any("threshold out of range" in e for e in errors)
    assert any("exact-match must have similarity 1.0" in e for e in errors)
