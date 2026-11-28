# Prompt Regression Report — [Suite name]

**Date:** [YYYY-MM-DD]
**Change under test:** [prompt / model version / system instruction — describe exactly what changed]
**Threshold:** [e.g. 0.85]
**Baseline source:** [which run the baselines were recorded from; tag `[ASSUMPTION]` if unverified]

## Result

**Overall: [PASS / FAIL] — [X]/[N] passed, [Y] failed**

| Case | Name | Status | Match | Similarity |
|------|------|--------|-------|------------|
| [ID] | [name] | [PASS/FAIL] | [exact-match / drift-within-tolerance / drift] | [0.0000] |

## Failures and dispositions

### [ID] — [name] (FAIL, similarity [0.0000])
- **Diff:**
  ```diff
  [paste the unified diff from the pipeline output]
  ```
- **Classification:** [real regression / acceptable rewording / bad baseline]
- **Action:** [fix prompt or model / accept with reason / fix baseline and re-run]
- **Owner:** [name]

## Notes
- [Any `[ASSUMPTION]`s, e.g. baseline provenance, threshold choice, inferred causes.]
- [Anything the comparison cannot judge: factual truth, safety, creative quality.]

## Recommendation
[Ship / Do not ship — and what must happen first.]
