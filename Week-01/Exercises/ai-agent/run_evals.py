"""Evaluate answer quality, tool path, and error handling independently."""

import json

from agent import run_agent

CASES = [
    {
        "name": "known shipped order",
        "request": "Where is order ORD-1001?",
        "expected_order_id": "ORD-1001",
        "expected_error": None,
        "answer_contains": "2026-12-27",
        "answer_must_not_contain": "couldn't find",
    },
    {
        "name": "missing order",
        "request": "Where is order ORD-9999?",
        "expected_order_id": "ORD-9999",
        "expected_error": "order_not_found",
        "answer_contains": "can't confirm",
        "answer_must_not_contain": "2026-12-27",
    },
    {
        "name": "no order ID",
        "request": "Can you check my order?",
        "expected_order_id": None,
        "expected_error": None,
        "answer_contains": "include an ID",
        "answer_must_not_contain": "Estimated delivery:",
    },
]


def evaluate_case(case):
    result = run_agent(case["request"])
    calls = [item for item in result["messages"] if item.get("type") == "function_call"]
    outputs = [item for item in result["messages"] if item.get("type") == "function_call_output"]

    if case["expected_order_id"] is None:
        path_ok = not calls and not outputs
        error_ok = not outputs
    else:
        path_ok = (
            len(calls) == 1
            and calls[0]["name"] == "get_order_status"
            and json.loads(calls[0]["arguments"]) == {"order_id": case["expected_order_id"]}
            and len(outputs) == 1
            and outputs[0]["call_id"] == calls[0]["call_id"]
        )
        tool_result = json.loads(outputs[0]["output"]) if outputs else {}
        error = tool_result.get("error", {}).get("code")
        error_ok = error == case["expected_error"]

    answer = result["answer"].lower()
    result_ok = (
        case["answer_contains"].lower() in answer
        and case["answer_must_not_contain"].lower() not in answer
    )
    return {"result": result_ok, "path": path_ok, "error": error_ok}


def main():
    all_passed = True
    for case in CASES:
        checks = evaluate_case(case)
        passed = all(checks.values())
        all_passed = all_passed and passed
        details = ", ".join(f"{name}={'PASS' if ok else 'FAIL'}" for name, ok in checks.items())
        print(f"{'PASS' if passed else 'FAIL'} {case['name']}: {details}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
