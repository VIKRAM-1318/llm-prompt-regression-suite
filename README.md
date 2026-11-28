# LLM Prompt Regression Suite

**Golden prompt tests for teams shipping LLM features — free.**

You changed a prompt, a system instruction, or a model version. Did anything break? This skill answers that with evidence: run a fixed golden prompt set against the change, compare recorded outputs, and get a pass/fail report with diffs. Offline, deterministic, and script-first — no live LLM calls, no API keys, no network.

## The problem

LLM outputs drift silently. A model upgrade, a "tiny" prompt tweak, or a new system message can change a classifier's label, break a JSON contract, or flip the tone of a summary — and nothing in a normal test suite catches it, because the output is text, not a boolean. Teams find out from users, not from CI.

## How it works

1. **Golden set** — a fixed list of prompts with recorded baseline outputs (`sample_data/sample_input.json`).
2. **Compare** — `scripts/main_pipeline.py` compares each new output to its baseline: exact match, drift within tolerance (difflib similarity ≥ threshold, default 0.85), or drift/fail. Diffs are shown as unified diffs.
3. **Validate** — `scripts/validate_output.py` checks the report's schema and that pass/fail counts are consistent.
4. **Triage** — classify each failure as a real regression, an acceptable rewording, or a bad baseline, using the decision matrix in `references/`.
5. **Gate** — block the release while `overall` is FAIL.

## File tree

```text
llm-prompt-regression-suite/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── LICENSE
├── requirements.txt
├── scripts/
│   ├── main_pipeline.py
│   └── validate_output.py
├── references/
│   ├── decision_matrix.md
│   └── failure_modes.md
├── templates/
│   └── output_template.md
├── sample_data/
│   ├── sample_input.json
│   └── expected_output.md
├── listing-sheet.md
├── linkedin-post-draft.md
└── github-showcase/
    └── README.md
```

## Quick start

```bash
# 1. Run the comparison on the bundled fictional sample (offline, no LLM calls)
python3 scripts/main_pipeline.py --input sample_data/sample_input.json \
  --json-out /tmp/regression-report.json --md-out /tmp/regression-report.md

# 2. Validate the report
python3 scripts/validate_output.py --report /tmp/regression-report.json

# 3. Replace the sample with your own golden set and repeat.
#    Keep the same JSON shape: cases with id, name, prompt,
#    baseline_output, new_output — plus meta.threshold.
```

Requirements: Python 3.8+ only. No third-party dependencies (stdlib only).

## Verified sample output

Dry run on the bundled fictional 6-prompt sample (threshold 0.85):

```text
Overall: FAIL — 4/6 passed, 2 failed (threshold 0.85)

| Case | Name | Status | Match | Similarity |
|------|------|--------|-------|------------|
| P-01 | support-ticket-classifier | PASS | exact-match | 1.0000 |
| P-02 | faq-answer-concise | PASS | drift-within-tolerance | 0.8901 |
| P-03 | product-summary-tone | FAIL | drift | 0.1421 |
| P-04 | extract-order-id | PASS | exact-match | 1.0000 |
| P-05 | json-format-greeting | FAIL | drift | 0.5333 |
| P-06 | refund-policy-yes-no | PASS | drift-within-tolerance | 0.9897 |
```

Validator: `VALIDATION OK: 6 cases, 4 passed, 2 failed, 0 errors`

The two failures are instructive, not noise: P-03 lost the product's key fact and friendly tone, and P-05 broke the JSON-only contract by replying in plain text. That is exactly what this suite is for.

See `sample_data/expected_output.md` for the full real dry-run output, including diffs.

## Limits & disclaimers

- Compares **recorded outputs**; it does not call a live model, grade factual truth, judge creative quality, or evaluate safety.
- Similarity is a text-overlap measure (difflib), not a semantic judge. A paraphrase can score low and a wrong answer can score high — triage every failure (Stage 4).
- Sample data is fictional and labelled as such; replace it with your own golden set before using this on real work.
- No customer results are claimed for this skill.

## Author

Vikram R — GitHub: [VIKRAM-1318](https://github.com/VIKRAM-1318) · Agensi: [agensi-io-creators-vikram-r](https://www.agensi.io/creators/agensi-io-creators-vikram-r) · LinkedIn: [vikram1318](https://www.linkedin.com/in/vikram1318)

Free skill (MIT). Install via Agensi: `mcp.agensi.io/mcp/auth`
