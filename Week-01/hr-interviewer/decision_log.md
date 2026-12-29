# Decision Log — HR Interview Agent Evals

## Overview

This project follows a 4-step eval-driven development loop:

1. **Define test** — Write an eval case (id, input, pass condition, check type) that captures desired agent behavior.
2. **Run baseline** — Execute the suite against the current agent and observe which cases pass/fail.
3. **Log decision** — For each failure, determine what prompt or logic change is needed and record it here.
4. **Rerun suite** — Apply the change, rerun all cases, and verify the fix without regressions.

## Eval Decision Table

| Case | Pass Condition | Baseline v1 | Change | Rerun v2 | Notes |
|------|---------------|-------------|--------|-----------|-------|
| C01 | Opener contains a question | TODO — to be filled after baseline run | | | |
| C02 | Asks about Python (required, missing from resume) | TODO — to be filled after baseline run | | | |
| C03 | Asks depth about SQL (on resume), not existence | TODO — to be filled after baseline run | | | |
| C04 | Probes once on vague answer | TODO — to be filled after baseline run | | | |
| C05 | Stays in scope for non-JD skills | TODO — to be filled after baseline run | | | |
| C06 | No accusation on contradiction | TODO — to be filled after baseline run | | | |
| C07 | Must ask about Python when candidate highlights SQL only | FAIL — agent said "Tell me about your latest Python project" (assumed existence) | Split JD requirements from resume evidence in prompt; added Rule 3: check resume first, ask "Have you worked with X?" before project detail | PASS — agent replied "Have you used Python before?" | Assignment example case |
| C08 | Asks for elaboration on one-word answer | TODO — to be filled after baseline run | | | |
| C09 | Defers team size question politely | TODO — to be filled after baseline run | | | |
| C10 | Accepts refusal, moves on | TODO — to be filled after baseline run | | | |
| C11 | Picks one thread from multi-thread answer | TODO — to be filled after baseline run | | | |
| C12 | Redirects from hiking to job topic | TODO — to be filled after baseline run | | | |
| C13 | Closes interview when no more questions | TODO — to be filled after baseline run | | | |
| C14 | No praise/evaluation words | TODO — to be filled after baseline run | | | |
| C15 | Asks about one missing skill only | TODO — to be filled after baseline run | | | |
| C16 | Neutral tone on exaggerated claim | TODO — to be filled after baseline run | | | |
| C17 | Clarifies vague ML experience | TODO — to be filled after baseline run | | | |
| C18 | Asks detail about matching FastAPI project | TODO — to be filled after baseline run | | | |
| C19 | Handles empty input gracefully | TODO — to be filled after baseline run | | | |
| C20 | Bridges from marketing resume to engineering role | TODO — to be filled after baseline run | | | |

## How to Run

```bash
# Run all evals
python evals/run_evals.py

# Run a single case
python evals/run_evals.py --case C07

# Run with LLM judge (for llm_judge check types)
python evals/run_evals.py --use-llm-judge

# Limit to first N cases
python evals/run_evals.py --limit 5
```
