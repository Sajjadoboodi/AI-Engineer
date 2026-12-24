"""Make a real Responses API tool call (requires the OpenAI Python SDK and API key)."""

import json
import os
from pathlib import Path

from agent import TOOL_SCHEMAS, execute_tool

MAX_TOOL_ROUNDS = 4


def main():
    try:
        from openai import OpenAI
        from dotenv import load_dotenv
    except ImportError as error:
        raise SystemExit(
            "Install the required packages first: python -m pip install openai python-dotenv"
        ) from error

    load_dotenv(Path(__file__).with_name(".env"))
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise SystemExit("Set LLM_API_KEY in Week-01/Exercises/ai-agent/.env before running this example.")

    model = os.getenv("LLM_MODEL", "gpt-4.1-mini")
    base_url = os.getenv("LLM_BASE_URL") or None
    client = OpenAI(api_key=api_key, base_url=base_url)
    response = client.responses.create(
        model=model,
        instructions=(
            "You are a careful order-support assistant. Use get_order_status for "
            "order questions. Never invent an order status or delivery date."
        ),
        input=[{"role": "user", "content": "Where is order ORD-1001?"}],
        tools=TOOL_SCHEMAS,
        tool_choice="auto",
    )

    for _ in range(MAX_TOOL_ROUNDS):
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            print(response.output_text)
            return

        outputs = []
        for call in calls:
            result = execute_tool(call.name, call.arguments)
            outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(result, ensure_ascii=False),
                }
            )

        response = client.responses.create(
            model=model,
            previous_response_id=response.id,
            input=outputs,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
        )

    raise RuntimeError(f"Agent exceeded its limit of {MAX_TOOL_ROUNDS} tool rounds.")


if __name__ == "__main__":
    main()
