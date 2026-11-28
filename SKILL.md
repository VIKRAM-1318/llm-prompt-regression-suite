---
name: llm-prompt-regression-suite
description: Run a golden prompt set against a model or prompt change, detect output drift with diffs, and report pass/fail — offline and deterministic, with no live LLM calls.
version: 1.0.0
when_to_use:
  - When a prompt, model version, or system instruction has changed and you need to know what broke before shipping.
  - When you want a repeatable golden-set check in CI or before a release.
  - When a teammate asks "did the new model change anything?" and you need evidence, not a feeling.
  - Do NOT use for judging open-ended creative quality, factual correctness against live data, or safety evaluation — this skill compares recorded outputs, it does not grade truth.
  - Do NOT use when you have no recorded baseline outputs; build the golden set first (Stage 1).
allowed-tools:
  - Read
  - Write
  - Bash (python3 scripts/main_pipeline.py, scripts/validate_output.py only)
---

# LLM Prompt Regression Suite

Golden prompt tests for teams shipping LLM features. Record a baseline, run the same prompts against the change, and get a pass/fail report with diffs — offline, deterministic, and script-first.

> **Sample run is offline/deterministic.** The sample compares recorded baseline vs new outputs from `sample_data/sample_input.json`. It does not call a live LLM, API, or network service.

## How it works

1. **Golden set** — a fixed list of prompts with recorded baseline outputs.
2. **Comparison** — each new output is compared to its baseline: exact match, similarity within tolerance, or drift.
3. **Report** — pass/fail per case with unified diffs, plus a JSON report for CI.

## Workflow

### Stage 1 — Define or confirm the golden set
- **Do:** Confirm the golden set file (default: `sample_data/sample_input.json`) exists and lists each prompt with its `baseline_output`. Check that the set covers the behaviours that matter: classification, extraction, format (e.g. JSON-only), tone, and yes/no answers.
- **Gate — PASS:** File exists, is valid JSON, has at least 1 case, and every case has `id`, `name`, `prompt`, `baseline_output`, and `new_output`. **FAIL:** Any missing field or unreadable file — stop and fix the input; do not proceed on a partial set.
- **[ASSUMPTION]:** If the user supplies a golden set without stating where the baselines came from, tag it `[ASSUMPTION] baseline outputs are user-supplied recordings; provenance unverified` and proceed only with the comparison. Never invent a baseline.

### Stage 2 — Run the comparison (script-first)
- **Do:** Run the pipeline, never hand-compare outputs:
  ```bash
  python3 scripts/main_pipeline.py --input sample_data/sample_input.json \
    --json-out /tmp/regression-report.json --md-out /tmp/regression-report.md
  ```
- **Gate — PASS:** Script exits and produces both reports. **FAIL:** Non-zero exit other than 1 (exit 1 means "overall FAIL — regressions found", which is a valid result, not a crash), missing output files, or a traceback — stop and fix the run.
- **Threshold:** Default similarity threshold is `0.85` (difflib `SequenceMatcher` ratio). Change it only with `--threshold` and record the value used in the report.

### Stage 3 — Validate the report
- **Do:** Run the validator on the JSON report:
  ```bash
  python3 scripts/validate_output.py --report /tmp/regression-report.json
  ```
- **Gate — PASS:** `VALIDATION OK: … 0 errors`. **FAIL:** Any validation error — the report is untrustworthy; re-run Stage 2 and inspect the input before reporting results.

### Stage 4 — Triage the failures
- **Do:** For each FAIL case, read the unified diff and classify it: (a) real regression — the new output lost required content or format; (b) acceptable rewording — meaning preserved but similarity below threshold, so raise the case or lower the threshold deliberately; (c) bad baseline — the baseline itself was wrong, so update the golden set and re-record. Use `references/decision_matrix.md` for threshold calls and `references/failure_modes.md` for common traps.
- **Gate — PASS:** Every FAIL has a written disposition (fix prompt/model, accept, or fix baseline) in the report. **FAIL:** Any FAIL left unclassified — do not ship with unexplained failures.
- **[ASSUMPTION]:** If a failure's cause is not visible in the diff, tag it `[ASSUMPTION] cause inferred from diff only; model internals not inspected` — never claim a root cause you cannot see.

### Stage 5 — Report and gate the release
- **Do:** Fill in `templates/output_template.md` with the real counts from the run and share the Markdown report. Recommend blocking the release when `overall` is FAIL until Stage 4 dispositions are resolved.
- **Gate — PASS:** Report contains the real pass/fail counts, threshold, and per-case diffs, and matches `sample_data/expected_output.md` format. **FAIL:** Counts that do not match the validator output, or any invented metric — re-run Stages 2–3.

## [ASSUMPTION] discipline
- Tag any unverified input, baseline provenance, threshold choice, or inferred cause with `[ASSUMPTION]`.
- Never invent metrics, URLs, paths, customer results, or model names. The sample model labels are fictional and labelled as such in the sample data.
- If the user asks for a result the recorded data cannot support, say so and state what extra evidence is needed.

## Security rules
- No hardcoded secrets, API keys, or credentials anywhere in this package. The pipeline makes no network calls.
- No external exfiltration: outputs are written only to paths the user chose (`--json-out` / `--md-out`).
- No `eval`/`exec` on untrusted input. Prompt text and outputs are treated as data, never executed.
- Do not paste real user data, PII, or production prompts into a golden set without the owner's approval; use fictional or redacted samples.

## Files
- `scripts/main_pipeline.py` — comparison pipeline (stdlib only).
- `scripts/validate_output.py` — report validator.
- `sample_data/sample_input.json` — fictional 6-prompt golden set.
- `sample_data/expected_output.md` — the real dry-run output for that sample.
- `references/decision_matrix.md` — threshold and triage heuristics.
- `references/failure_modes.md` — common traps and recovery.
- `templates/output_template.md` — regression report scaffold.

## Verified sample result
Dry run on the bundled fictional sample (threshold 0.85): **Overall FAIL — 4/6 passed, 2 failed** (P-03 product-summary-tone, similarity 0.1421; P-05 json-format-greeting, similarity 0.5333). Validator: `VALIDATION OK: 6 cases, 4 passed, 2 failed, 0 errors`.
