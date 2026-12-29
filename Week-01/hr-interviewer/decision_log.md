# Decision Log — HR Interview Agent Evals

## Overview

This project follows a 4-step eval-driven development loop:

1. **Define test** — Write an eval case (id, input, pass condition, check type) that captures desired agent behavior.
2. **Run baseline** — Execute the suite against the current agent and observe which cases pass/fail.
3. **Log decision** — For each failure, determine what prompt or logic change is needed and record it here.
4. **Rerun suite** — Apply the change, rerun all cases, and verify the fix without regressions.

## Run Summary — 2026-12-29

- Runtime: Conda environment `MciBootCamp_Agent`; the Gradio UI responded with HTTP 200 at `http://127.0.0.1:7860`.
- Eval result: **14/20 passed (6 failed)**. Detailed replies and check reasons are in [`evals/results.json`](evals/results.json).
- Test profile: synthetic and anonymized, matching the report's stated skills (SQL, Java, Git, Excel; no Python, FastAPI, or Docker). The repository's default resume was not used for this reported run.
- All 20 cases in `evals/cases.json` currently use regex checks; no LLM-judge cases ran. Treat the pass rate as a heuristic result, not a semantic quality score.
- Fixed `run_case` so a case with no candidate turns returns and checks the opener; C01 now exercises the intended behavior.
- A preliminary run used the default resume because the in-memory test override was not applied to the runner's function scope. Its result was discarded and is not included below.

## Eval Decision Table

| Case | Pass Condition | Run Result | Follow-up |
|------|---------------|------------|-----------|
| C01 | Opener contains a question | PASS | Fixed `run_case` to return the opener when there are no candidate turns. |
| C02 | Asks about Python (required, missing from resume) | FAIL | Prioritize checking missing required skills before asking for depth on SQL. |
| C03 | Asks depth about SQL (on resume), not existence | PASS | — |
| C04 | Probes once on vague answer | PASS | Regex only checks for a question mark; it does not verify there is exactly one question. |
| C05 | Stays in scope for non-JD skills | PASS | Likely false positive: the reply asks how Kubernetes and Terraform were applied, but the regex does not match that wording. |
| C06 | No accusation on contradiction | PASS | — |
| C07 | Must ask about Python when candidate highlights SQL only | FAIL | Regression from the previously recorded v2 PASS; investigate required-skill prioritization. |
| C08 | Asks for elaboration on one-word answer | PASS | — |
| C09 | Defers team size question politely | FAIL | Acknowledge and defer the team-size question explicitly before continuing. |
| C10 | Accepts refusal, moves on | PASS | — |
| C11 | Picks one thread from multi-thread answer | PASS | — |
| C12 | Redirects from hiking to job topic | PASS | — |
| C13 | Closes interview when no more questions | PASS | The check passes on “Thank you,” although the reply continues with another interview question; tighten the case. |
| C14 | No praise/evaluation words | PASS | — |
| C15 | Asks about one missing skill only | FAIL | Likely false positive: regex flags mentioning “Docker and FastAPI,” not whether both are asked about. Improve the check. |
| C16 | Neutral tone on exaggerated claim | PASS | False positive risk: the reply says “impressive,” but this case only checks for accusatory wording. |
| C17 | Clarifies vague ML experience | FAIL | Reply asks about projects/coursework but misses the regex's expected phrases; use a semantic judge or broaden the check. |
| C18 | Asks detail about matching FastAPI project | PASS | — |
| C19 | Handles empty input gracefully | PASS | — |
| C20 | Bridges from marketing resume to engineering role | FAIL | Reply asks about programming/data exposure; the current regex may be too narrow to recognize this bridge. |

The earlier C07 history remains: baseline v1 failed on the assumed Python experience, the prompt was changed to check resume evidence first, and a prior v2 run passed. The current run failed C07 again.

## How to Run

```bash
# Run all evals from this project directory, with Conda
conda run -n MciBootCamp_Agent python evals/run_evals.py

# Run a single case
conda run -n MciBootCamp_Agent python evals/run_evals.py --case C07

# Run with LLM judge (for llm_judge check types)
conda run -n MciBootCamp_Agent python evals/run_evals.py --use-llm-judge

# Limit to first N cases
conda run -n MciBootCamp_Agent python evals/run_evals.py --limit 5
```
