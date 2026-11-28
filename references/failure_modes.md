# Failure Modes — Common Traps & Recovery

## 1. The golden set tests the wrong thing
- **Trap:** Cases are all easy prompts the model never gets wrong, so the suite is always green and useless.
- **Recovery:** Add cases from real past incidents: the classifier label that flipped, the JSON that broke, the summary that dropped a number. One case per past incident.

## 2. Baselines recorded from a broken run
- **Trap:** Baselines were captured after a bad deploy, so the suite now defends the bug.
- **Recovery:** Re-record baselines from a known-good run, note the source run in the report, and re-run. Tag provenance as `[ASSUMPTION]` if the source run cannot be verified.

## 3. Threshold tuned to the sample
- **Trap:** Threshold lowered until the sample passes; the suite then passes everything.
- **Recovery:** Fix the threshold per case type (see `decision_matrix.md`), record it, and disposition failures instead of tuning them away.

## 4. Similarity used as a truth judge
- **Trap:** Treating a 0.9 similarity as "correct". A negated sentence or a swapped number can score 0.9.
- **Recovery:** Exact-match cases for labels, IDs, yes/no, and JSON. Read the diff on every FAIL and on any PASS below 0.95 for short answers.

## 5. Flaky comparison from non-deterministic sampling
- **Trap:** Comparing outputs from a model run with temperature > 0 gives different text each run, so the suite fails randomly.
- **Recovery:** Record baselines and new outputs with temperature 0 (or fixed seed) for regression runs. This skill compares *recorded* outputs; make the recording deterministic.

## 6. Empty or truncated new output scores as a pass
- **Trap:** Two empty strings are "identical" (similarity 1.0); a truncated output can still score high.
- **Recovery:** Treat empty new output as FAIL. Check the end of long outputs for mid-sentence cut-offs during triage.

## 7. Golden set rots
- **Trap:** Product behaviour intentionally changed months ago; the suite fails forever and the team starts ignoring it.
- **Recovery:** Review the golden set on every intentional behaviour change, update baselines deliberately, and record the change. An ignored red suite is worse than no suite.

## 8. Real data or secrets in the golden set
- **Trap:** Production prompts, customer text, or API keys committed into the golden set file.
- **Recovery:** Use fictional or redacted samples (as in this package). Rotate any exposed secret immediately and remove it from history; never "fix" it by editing only the current file.

## 9. Reporting counts that don't match the run
- **Trap:** Hand-typing pass/fail numbers into a report or post, and getting them wrong.
- **Recovery:** Always run `scripts/validate_output.py` and copy counts from its output. Never hand-edit counts.
