"""A tiny, offline tool-calling agent harness for the AI Agent Foundations exercise."""

import json
import re

ORDERS = {
    "ORD-1001": {"status": "shipped", "estimated_delivery": "2026-12-27"},
    "ORD-1002": {"status": "processing", "estimated_delivery": None},
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "get_order_status",
        "description": (
            "Look up one order by its customer-facing order ID, such as ORD-1001. "
            "Use this when the user asks about an order's status or delivery estimate. "
            "Returns the status and an estimate only when one is available."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "Order ID in the format ORD-1234.",
                }
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
        "strict": True,
    }
]


def get_order_status(order_id):
    """Return one fictional order or a stable not-found error."""
    normalized_id = order_id.strip().upper()
    order = ORDERS.get(normalized_id)
    if order is None:
        return {
            "ok": False,
            "error": {
                "code": "order_not_found",
                "message": f"No order was found for {normalized_id}.",
            },
        }

    return {
        "ok": True,
        "order_id": normalized_id,
        "status": order["status"],
        "estimated_delivery": order["estimated_delivery"],
    }


FUNCTIONS = {"get_order_status": get_order_status}


def execute_tool(name, arguments_text):
    """Validate a proposed call, then execute only an allow-listed tool."""
    if not isinstance(name, str) or name not in FUNCTIONS:
        return {"ok": False, "error": {"code": "unknown_tool", "message": "Tool is not allowed."}}
    if not isinstance(arguments_text, str):
        return {
            "ok": False,
            "error": {"code": "invalid_arguments", "message": "Arguments must be a JSON string."},
        }

    try:
        arguments = json.loads(arguments_text)
    except json.JSONDecodeError:
        return {
            "ok": False,
            "error": {"code": "invalid_arguments", "message": "Arguments must be valid JSON."},
        }

    if not isinstance(arguments, dict) or set(arguments) != {"order_id"}:
        return {
            "ok": False,
            "error": {
                "code": "invalid_arguments",
                "message": "Expected exactly one string argument: order_id.",
            },
        }

    order_id = arguments["order_id"]
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD-\d{4}", order_id.strip(), re.IGNORECASE):
        return {
            "ok": False,
            "error": {
                "code": "invalid_arguments",
                "message": "order_id must match the format ORD-1234.",
            },
        }

    return FUNCTIONS[name](order_id)


def fake_model(messages, tools):
    """A predictable stand-in for a model; it proposes a tool call, never runs it."""
    del tools
    tool_outputs = [item for item in messages if item.get("type") == "function_call_output"]
    if tool_outputs:
        result = json.loads(tool_outputs[-1]["output"])
        if not result["ok"]:
            return {
                "type": "message",
                "text": "I couldn't find that order, so I can't confirm its status or delivery date.",
            }

        delivery = result["estimated_delivery"]
        if delivery:
            return {
                "type": "message",
                "text": (
                    f"Order {result['order_id']} is {result['status']}. "
                    f"Estimated delivery: {delivery}."
                ),
            }
        return {
            "type": "message",
            "text": f"Order {result['order_id']} is {result['status']}. No delivery estimate is available.",
        }

    user_message = next(item["content"] for item in reversed(messages) if item.get("role") == "user")
    order_match = re.search(r"\bORD-\d{4}\b", user_message, re.IGNORECASE)
    if order_match and "order" in user_message.lower():
        return {
            "type": "function_call",
            "call_id": "call_order_lookup_1",
            "name": "get_order_status",
            "arguments": json.dumps({"order_id": order_match.group(0)}, ensure_ascii=False),
        }

    return {
        "type": "message",
        "text": "I can look up an order if you include an ID such as ORD-1001.",
    }


def run_agent(user_message, model=fake_model, max_steps=4):
    """Run a bounded model/tool loop and keep every result linked to its call."""
    messages = [{"role": "user", "content": user_message}]

    for _ in range(max_steps):
        decision = model(messages, TOOL_SCHEMAS)
        if not isinstance(decision, dict):
            return {
                "answer": "The model returned an invalid response.",
                "messages": messages,
                "stop_reason": "invalid_model_response",
            }

        if decision.get("type") == "message" and isinstance(decision.get("text"), str):
            messages.append({"role": "assistant", "content": decision["text"]})
            return {"answer": decision["text"], "messages": messages, "stop_reason": "completed"}

        if decision.get("type") != "function_call":
            return {
                "answer": "The model returned an unsupported response.",
                "messages": messages,
                "stop_reason": "invalid_model_response",
            }

        call_id = decision.get("call_id")
        if not isinstance(call_id, str) or not call_id:
            return {
                "answer": "The model returned a tool call without a call ID.",
                "messages": messages,
                "stop_reason": "invalid_tool_call",
            }

        name = decision.get("name")
        arguments_text = decision.get("arguments")
        messages.append(
            {
                "type": "function_call",
                "call_id": call_id,
                "name": name,
                "arguments": arguments_text,
            }
        )
        result = execute_tool(name, arguments_text)
        messages.append(
            {
                "type": "function_call_output",
                "call_id": call_id,
                "output": json.dumps(result, ensure_ascii=False),
            }
        )

    answer = f"I stopped after {max_steps} tool-call steps to avoid an endless loop."
    messages.append({"role": "assistant", "content": answer})
    return {"answer": answer, "messages": messages, "stop_reason": "max_steps"}
