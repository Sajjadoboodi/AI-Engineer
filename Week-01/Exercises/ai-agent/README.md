# AI Agent Foundations

A small, runnable exercise about the parts around an AI model: messages, APIs
and SDKs, a tool-calling harness, tool design, evaluations, memory, and
"dreaming." It uses only Python's standard library for the offline exercise.

## What you will learn

1. **Message roles** describe who is speaking and where instructions come
   from. `system` holds platform-level instructions, `developer` holds
   application instructions, `user` holds the request, and `assistant` holds
   model output. A tool call is an assistant request, not tool execution. Your
   program executes it and returns its result linked to that specific call.
2. **An API** is the service's request/response contract. An **SDK** is a
   library that helps your program use that contract. The SDK example in
   `responses_api_example.py` calls `client.responses.create(...)`.
3. **An agent harness** owns the tool allow-list, argument checks, execution,
   result handoff, and a maximum number of model/tool turns. The model may
   suggest a call; it does not execute Python code.
4. **Tool design** affects which tool the model can choose and how safely it
   can use it. Compare the intentionally broad
   `query_database(query)` with the narrow `get_order_status(order_id)` in the
   discussion below and in the tool schema in `agent.py`.
5. **Evaluations** check the answer, the execution path, and error behavior as
   separate things. A missing order must not result in a made-up delivery
   date.
6. **Memory** stores a durable preference in SQLite and reads it only when
   relevant. A one-time request such as "write this answer in detail" takes
   precedence for that answer but does not update the stored preference.
7. **Dreaming** here means a deliberately simple offline reflection pass. It
   stages explicit preference episodes for review; it does not silently infer
   or save a permanent preference. This is an exercise pattern, not a feature
   provided by the OpenAI API.

## Run the offline exercise

From this directory:

```powershell
python -m unittest discover -s tests -v
python run_evals.py
```

The order records are fictional and live in `agent.py`. The fake model makes
the tool call so tests and evals need no network, API key, or third-party
package.

## Try the Responses API SDK example

Install the OpenAI Python SDK and dotenv loader:

```powershell
python -m pip install openai python-dotenv
Copy-Item .env.example .env
```

Set `LLM_API_KEY`, `LLM_MODEL`, and `LLM_BASE_URL` in `.env`, then run:

```powershell
python responses_api_example.py
```

`LLM_BASE_URL` should be the API base URL for your provider; leave it empty to
use OpenAI's default URL. The example defaults `LLM_MODEL` to `gpt-4.1-mini`
when it is not set. This makes a real API request and may incur usage charges.
It sends fictional order IDs only. Keep `.env` private; it is ignored by Git.

## Tool design: broad vs. specific

| Design choice | `query_database(query)` | `get_order_status(order_id)` |
|---|---|---|
| Name | Generic; many possible meanings | Says the exact job |
| Description | Must explain which tables, syntax, and limits | Can say when to use it and what it returns |
| Input | Free-form query; hard to validate | One required string with an order-ID format |
| Output | Unpredictable rows and possibly excess data | A small status object with an optional estimate |
| Error | Database/parser details may leak or confuse | Stable `order_not_found` error |
| Safety | Could allow arbitrary or overly broad reads | Restricts the operation to one lookup |

A tool schema is a contract for the model, not a security boundary. The harness
still checks the tool name and arguments before dispatching it. Do not expose a
general-purpose database query tool to a customer-facing agent.

## Message and tool-result shapes

In Chat Completions, an assistant tool request includes a tool-call `id`; after
the program runs it, the result is sent as a `role: "tool"` message with the
matching `tool_call_id`.

In the Responses API, a tool request is an output item of type
`function_call`, with a `call_id`. The program returns a
`function_call_output` whose `call_id` matches. The Responses API example shows
the complete cycle. In both APIs, the application—not the model—executes the
tool and must preserve the call/result link.

## Suggested experiments

- Change the order ID in `fake_model` and see how the missing-order eval checks
  the call arguments, error result, and final answer independently.
- Make a looping fake model and lower `max_steps`; the harness must stop.
- Change the schema description or input shape, then think through how the
  model's tool choice and the harness's validation change.
- Save a `writing_style` preference, ask for a different style once, and
  confirm the one-time override did not alter SQLite.
- Add an explicit preference episode, inspect its dream candidate, and approve
  it. Confirm an unmarked episode is never promoted.
