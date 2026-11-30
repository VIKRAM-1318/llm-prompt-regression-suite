# LLM Prompt Regression Suite

**Offline, deterministic golden prompt regression testing for production LLM workflows.**

When you update a prompt, system instruction, or model version, silent output drift can break JSON contracts, flip classifiers, or degrade tone. This suite runs a fixed golden prompt set against recorded new outputs, computes deterministic `difflib` similarity and unified diffs, validates report integrity, and gates releases with a clear PASS/FAIL verdict — with zero live LLM calls, API keys, or network access.

## Key Features

- **Offline & deterministic** — uses Python stdlib `difflib.SequenceMatcher` and unified diffs; no external API calls or runtime dependencies.
- **Configurable threshold** — reads `meta.threshold` from the golden set JSON or accepts `--threshold` on the CLI (default `0.85`).
- **Schema & consistency validator** — `scripts/validate_output.py` verifies required keys, finite `[0, 1]` similarity/threshold bounds, and exact pass/fail count consistency.
- **Triage & failure-mode references** — `references/decision_matrix.md` and `references/failure_modes.md` guide release gating between real regressions, acceptable rewording, and stale baselines.
- **Automated unit tests** — `pytest` suite (`tests/test_regression_suite.py`) covering end-to-end sample execution, threshold overrides, malformed input rejection, and validator edge cases.

## Architecture

```mermaid
flowchart LR
    A["Golden Set JSON (cases + meta.threshold)"] --> B["scripts/main_pipeline.py"]
    B --> C["Exact Match & difflib Similarity"]
    C --> D["JSON & Markdown Reports + Unified Diffs"]
    D --> E["scripts/validate_output.py"]
    E -->|Exit 0| F["Triage via references/decision_matrix.md"]
    E -->|Exit 1 / 2| G["Block Release Gate"]
```

## CLI & Report Preview

```text
+------------------------------------------------------------------------+
| Prompt Regression Report — Overall: FAIL (4/6 passed, 2 failed, t=0.85)|
+------+---------------------------+--------+------------------------+---+
| Case | Name                      | Status | Match                  |Sim|
+------+---------------------------+--------+------------------------+---+
| P-01 | support-ticket-classifier | PASS   | exact-match            |1.0|
| P-02 | faq-answer-concise        | PASS   | drift-within-tolerance |0.89|
| P-03 | product-summary-tone      | FAIL   | drift                  |0.14|
| P-04 | extract-order-id          | PASS   | exact-match            |1.0|
| P-05 | json-format-greeting      | FAIL   | drift                  |0.53|
| P-06 | refund-policy-yes-no      | PASS   | drift-within-tolerance |0.99|
+------+---------------------------+--------+------------------------+---+
| Validator: VALIDATION OK: 6 cases, 4 passed, 2 failed, 0 errors        |
+------------------------------------------------------------------------+
```

## Repository Structure

```text
llm-prompt-regression-suite/
├── SKILL.md                    # Workflow definition & gating rules
├── README.md                   # Documentation, architecture, and usage
├── CHANGELOG.md                # Release history
├── LICENSE                     # MIT License
├── requirements.txt            # Stdlib-only note (Python 3.8+)
├── .gitignore                  # Python, test cache, and env ignores
├── scripts/
│   ├── main_pipeline.py        # Offline regression runner & Markdown/JSON exporter
│   └── validate_output.py      # Report schema & count-consistency validator
├── tests/
│   └── test_regression_suite.py # Pytest unit tests
├── references/
│   ├── decision_matrix.md      # Triage matrix for regressions vs. baseline updates
│   └── failure_modes.md        # Common drift patterns and mitigations
├── templates/
│   └── output_template.md      # Report template
└── sample_data/
    ├── sample_input.json       # Fictional 6-case golden prompt set
    └── expected_output.md      # Reference dry-run output
```

## Setup

Python 3.8+ is required. The pipeline and validator use only the Python standard library.

```bash
git clone https://github.com/VIKRAM-1318/llm-prompt-regression-suite.git
cd llm-prompt-regression-suite
```

To run the unit test suite, install `pytest`:

```bash
python -m pip install pytest
```

## Usage

```bash
# 1. Run comparison on the bundled sample golden set
python scripts/main_pipeline.py --input sample_data/sample_input.json --json-out out/regression-report.json --md-out out/regression-report.md

# 2. Validate the generated JSON report
python scripts/validate_output.py --report out/regression-report.json
```

Exit codes for `main_pipeline.py`:
- `0`: all cases passed (`overall == "PASS"`)
- `1`: one or more cases failed (`overall == "FAIL"`)
- `2`: invalid CLI arguments, missing file, or malformed input JSON

## Testing

```bash
python -m py_compile scripts/main_pipeline.py scripts/validate_output.py tests/test_regression_suite.py
python -m pytest -v
```

## Limits & Disclaimers

- Compares **recorded outputs**; it does not call a live model, grade factual truth, or evaluate safety.
- Similarity is lexical (`difflib`), not semantic. Always triage failed cases using `references/decision_matrix.md`.
- `sample_data/sample_input.json` contains fictional demonstration data only.

## License

MIT — see [LICENSE](LICENSE).
