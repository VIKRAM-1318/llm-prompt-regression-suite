# Decision Matrix — Prompt Regression Thresholds & Triage

Opinionated senior heuristics for deciding what counts as a regression and what to do about it. These are rules of thumb for the deterministic comparison in this skill (difflib similarity), not universal truths.

## 1. Choosing a threshold

| Output type | Suggested threshold | Why |
|---|---|---|
| Exact structured output (IDs, labels, JSON, enums) | 1.0 (exact match only) | Any deviation is a contract break. Use exact-match cases, not similarity. |
| Short factual answers (yes/no, single entity) | 0.95 | One changed word can flip meaning; tolerate only spelling/punctuation drift. |
| One-sentence answers / summaries | 0.85 (default) | Rewording is common; key facts must survive. |
| Multi-sentence / long-form prose | 0.75–0.80 | Paraphrase is expected; check facts and structure, not wording. |
| Creative / open-ended text | Do not use similarity | Use a human or LLM judge instead; this skill's comparison is the wrong tool. |

Rules:
- **One threshold per case type, not one global number.** Record the threshold per case in the report; a single 0.85 for JSON and prose alike is a bug.
- **Never lower the threshold to make a run green.** If a case fails, disposition it (fix prompt, accept rewording, fix baseline) and record the reason. A lowered threshold without a note is a hidden acceptance.
- **Start at 0.85, then calibrate.** Run the suite twice on a known-good change; if good rewordings fail, the threshold is too high for that case type, not the model too different.

## 2. Triaging a FAIL

| Diff shows | Classification | Action |
|---|---|---|
| Required fact, entity, or number missing or changed | Real regression | Fix the prompt/model; do not ship. |
| Format contract broken (JSON became prose, label became a sentence) | Real regression | Fix the prompt/model; add an exact-match case for that format. |
| Same meaning, different words; facts intact | Acceptable rewording | Accept the case, record the reason, optionally raise the case threshold. |
| Baseline was wrong or outdated | Bad baseline | Fix the golden set, re-record the baseline, re-run. |
| Tone/style shifted but facts intact | Judgement call | If tone is a product requirement, treat as regression; if not, accept and note it. |
| Output got longer/shorter but content matches | Usually acceptable | Check for truncation (cut-off mid-sentence = regression). |

## 3. When similarity lies

- **High similarity, wrong answer:** "Yes, a monthly plan can be cancelled" vs "No, a monthly plan can be cancelled" scores high but means the opposite. Mitigation: exact-match cases for yes/no and labels; never rely on similarity alone for short answers.
- **Low similarity, right answer:** a correct paraphrase of a summary can score 0.5. Mitigation: read the diff (Stage 4), don't auto-fail on the number.
- **Empty vs empty:** two empty outputs score 1.0. Mitigation: treat an empty new output as FAIL regardless of similarity — an empty answer is a regression.

## 4. Golden-set hygiene

- Keep the set small and meaningful: 10–30 cases covering each behaviour once beats 200 near-duplicates.
- One behaviour per case. A case that tests tone *and* format *and* facts gives a diff nobody can triage.
- Version the golden set with the prompt: when the intended behaviour changes, update the baseline deliberately and note it in the changelog — never silently edit a baseline to make a run pass.
- Re-record baselines only from a known-good run, and say which run it was.
