#!/usr/bin/env python3
"""
Eval runner for the HR Interview Agent.
Loads cases.json, runs each case against InterviewAgent, checks results.
Supports regex-based checks and optional LLM judge mode.
"""

import sys
import os
import json
import re
import argparse
from pathlib import Path
from datetime import datetime

# Add parent dir to path so we can import agent
PARENT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PARENT))

from agent import InterviewAgent, run_case

EVALS_DIR = Path(__file__).resolve().parent
CASES_FILE = EVALS_DIR / "cases.json"
RESULTS_FILE = EVALS_DIR / "results.json"


def load_cases() -> list:
    """Load eval cases from JSON file."""
    with open(CASES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_jd_resume():
    """Load JD and resume text."""
    jd = (PARENT / "jd.txt").read_text(encoding="utf-8")
    resume = (PARENT / "resume.txt").read_text(encoding="utf-8")
    return jd, resume


def check_regex(reply: str, check_type: str, check_arg: str) -> tuple:
    """
    Run a regex check on the agent reply.
    Returns (passed: bool, reason: str).
    """
    try:
        pattern = re.compile(check_arg)
    except re.error as e:
        return False, f"Invalid regex: {e}"

    if check_type == "regex_positive":
        match = pattern.search(reply)
        if match:
            return True, f"Pattern found: {match.group()!r}"
        else:
            return False, f"Pattern not found: {check_arg!r}"
    elif check_type == "regex_negative":
        match = pattern.search(reply)
        if match:
            return False, f"Pattern found (should not): {match.group()!r}"
        else:
            return True, f"Pattern correctly absent: {check_arg!r}"
    else:
        return False, f"Unknown check_type: {check_type}"


def check_llm_judge(reply: str, pass_condition: str, model: str = None) -> tuple:
    """
    Use LLM to judge the reply against the pass_condition.
    Returns (passed: bool, reason: str).
    """
    try:
        from openai import OpenAI
        api_key = os.environ.get("OPENAI_API_KEY", "")
        base_url = os.environ.get("OPENAI_BASE_URL", None)
        if base_url:
            client = OpenAI(api_key=api_key, base_url=base_url)
        else:
            client = OpenAI(api_key=api_key)

        judge_model = model or os.environ.get("HR_AGENT_MODEL", "gpt-4o")

        judge_prompt = f"""You are an eval judge. Given the agent reply and a pass condition, determine if the condition is met.

Pass condition: {pass_condition}

Agent reply:
{reply}

Respond with ONLY a JSON object: {{"pass": true/false, "reason": "short explanation"}}"""

        response = client.chat.completions.create(
            model=judge_model,
            messages=[{"role": "user", "content": judge_prompt}],
            temperature=0.0,
            max_tokens=200,
        )

        content = response.choices[0].message.content.strip()
        # Try to parse JSON from the response
        result = json.loads(content)
        return bool(result.get("pass", False)), result.get("reason", "No reason provided")

    except json.JSONDecodeError:
        return False, f"Judge returned non-JSON: {content[:100]}"
    except Exception as e:
        return False, f"Judge error: {e}"


def run_evals(use_llm_judge: bool = False, single_case: str = None, limit: int = None,
              model: str = None):
    """Run the eval suite."""
    cases = load_cases()
    jd, resume = load_jd_resume()

    # Filter cases
    if single_case:
        cases = [c for c in cases if c["id"] == single_case]
        if not cases:
            print(f"Error: Case {single_case} not found.")
            sys.exit(1)

    if limit:
        cases = cases[:limit]

    print(f"Running {len(cases)} eval case(s)...")
    print("-" * 70)

    results = []
    passed_count = 0

    for case in cases:
        case_id = case["id"]
        turns = case["turns"]
        check_type = case["check_type"]
        check_arg = case["check_arg"]
        pass_condition = case["pass_condition"]

        print(f"  [{case_id}] {case['description']}")

        try:
            # Run the case
            last_reply = run_case(jd, resume, turns, model=model)

            # Check result
            if check_type in ("regex_positive", "regex_negative"):
                passed, reason = check_regex(last_reply, check_type, check_arg)
            elif check_type == "llm_judge" or use_llm_judge:
                passed, reason = check_llm_judge(last_reply, pass_condition, model=model)
            else:
                passed, reason = check_regex(last_reply, check_type, check_arg)

        except RuntimeError as e:
            passed = False
            reason = f"Runtime error: {e}"
            last_reply = "[ERROR]"
        except Exception as e:
            passed = False
            reason = f"Unexpected error: {e}"
            last_reply = "[ERROR]"

        status = "PASS ✓" if passed else "FAIL ✗"
        if passed:
            passed_count += 1

        results.append({
            "id": case_id,
            "passed": passed,
            "reason": reason,
            "reply_preview": last_reply[:200] if last_reply else "",
        })

        print(f"    {status} — {reason}")
        print()

    # Summary
    print("-" * 70)
    print(f"Results: {passed_count}/{len(results)} passed")

    # Write results
    timestamp = datetime.now().isoformat()
    output = {
        "timestamp": timestamp,
        "total": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "results": results,
    }

    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Results written to: {RESULTS_FILE}")

    # Append summary line
    summary_line = f"[{timestamp}] {passed_count}/{len(results)} passed\n"
    summary_file = EVALS_DIR / "summary.log"
    with open(summary_file, "a", encoding="utf-8") as f:
        f.write(summary_line)


def main():
    parser = argparse.ArgumentParser(description="Run HR Agent evals")
    parser.add_argument("--use-llm-judge", action="store_true", help="Use LLM judge for all checks")
    parser.add_argument("--case", type=str, default=None, help="Run a single case by ID (e.g., C07)")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of cases to run")
    parser.add_argument("--model", type=str, default=None, help="Model to use (default: from env)")

    args = parser.parse_args()

    # Check API key unless only doing regex checks
    api_key = os.environ.get("OPENAI_API_KEY", "")
    cases = load_cases()

    # Determine if we need API
    needs_api = False
    if args.use_llm_judge:
        needs_api = True
    elif args.case:
        target = [c for c in cases if c["id"] == args.case]
        if target and target[0]["check_type"] == "llm_judge":
            needs_api = True
    else:
        # Check if any case uses llm_judge
        for c in cases:
            if c["check_type"] == "llm_judge":
                needs_api = True
                break

    if needs_api and not api_key:
        print("Error: OPENAI_API_KEY is required for this operation.")
        print("Export your key: export OPENAI_API_KEY=sk-...")
        sys.exit(1)

    run_evals(
        use_llm_judge=args.use_llm_judge,
        single_case=args.case,
        limit=args.limit,
        model=args.model,
    )


if __name__ == "__main__":
    main()
