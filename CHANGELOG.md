# Changelog

## v1.0.0 — 2026-11-29

Initial release.

- Golden prompt regression comparison pipeline (`scripts/main_pipeline.py`): exact-match, drift-within-tolerance (difflib similarity, default threshold 0.85), and drift/fail classification with unified diffs; JSON + Markdown reports; offline and deterministic, no live LLM calls.
- Report validator (`scripts/validate_output.py`): schema, count consistency, and range checks.
- Fictional 6-prompt sample golden set (`sample_data/sample_input.json`) covering classification, FAQ, summarisation tone, extraction, JSON format, and yes/no answers.
- Verified dry run: overall FAIL — 4/6 passed, 2 failed; validator reports 0 errors. Full real output in `sample_data/expected_output.md`.
- References: threshold/triage decision matrix and common failure modes.
- Report scaffold template (`templates/output_template.md`).
- Free skill (MIT licence).
