import json
import sqlite3
import unittest

from agent import execute_tool, run_agent
from memory import (
    approve_dream_candidate,
    dream_candidates,
    get_preference,
    initialize_memory,
    preference_for_request,
    record_episode,
    remember_preference,
)
from run_evals import CASES, evaluate_case


class AgentTests(unittest.TestCase):
    def test_missing_order_checks_answer_path_and_error(self):
        checks = evaluate_case(CASES[1])
        self.assertEqual(checks, {"result": True, "path": True, "error": True})

    def test_tool_call_result_is_linked_by_call_id(self):
        result = run_agent("Where is order ORD-1001?")
        call = next(item for item in result["messages"] if item.get("type") == "function_call")
        output = next(
            item for item in result["messages"] if item.get("type") == "function_call_output"
        )
        self.assertEqual(output["call_id"], call["call_id"])
        self.assertIn("2026-12-27", result["answer"])

    def test_harness_stops_a_model_that_keeps_requesting_tools(self):
        def looping_model(messages, tools):
            del messages, tools
            return {
                "type": "function_call",
                "call_id": "loop",
                "name": "get_order_status",
                "arguments": json.dumps({"order_id": "ORD-9999"}),
            }

        result = run_agent("Where is order ORD-9999?", model=looping_model, max_steps=2)
        self.assertEqual(result["stop_reason"], "max_steps")
        self.assertEqual(
            sum(item.get("type") == "function_call" for item in result["messages"]),
            2,
        )

    def test_harness_rejects_unapproved_tool_and_bad_arguments(self):
        unknown_tool = execute_tool("query_database", '{"query": "select *"}')
        malformed_name = execute_tool({}, "{}")
        bad_arguments = execute_tool("get_order_status", '{"order_id": "ORD-1001", "extra": true}')

        self.assertEqual(unknown_tool["error"]["code"], "unknown_tool")
        self.assertEqual(malformed_name["error"]["code"], "unknown_tool")
        self.assertEqual(bad_arguments["error"]["code"], "invalid_arguments")


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        initialize_memory(self.connection)

    def tearDown(self):
        self.connection.close()

    def test_one_time_override_is_relevant_to_this_answer_only(self):
        remember_preference(self.connection, "user-1", "writing_style", "concise")

        self.assertEqual(
            preference_for_request(self.connection, "user-1", "writing_style"),
            "concise",
        )
        self.assertEqual(
            preference_for_request(
                self.connection,
                "user-1",
                "writing_style",
                one_time_override="detailed",
            ),
            "detailed",
        )
        self.assertIsNone(preference_for_request(self.connection, "user-1", "order_lookup"))
        self.assertEqual(get_preference(self.connection, "user-1", "writing_style"), "concise")

    def test_dreaming_stages_explicit_episode_until_approved(self):
        explicit_id = record_episode(
            self.connection, "user-1", "writing_style", "concise", explicit=True
        )
        record_episode(self.connection, "user-1", "writing_style", "always use bullets")

        candidates = dream_candidates(self.connection, "user-1")
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["episode_id"], explicit_id)
        self.assertIsNone(get_preference(self.connection, "user-1", "writing_style"))

        approve_dream_candidate(self.connection, "user-1", explicit_id)
        self.assertEqual(get_preference(self.connection, "user-1", "writing_style"), "concise")
        self.assertEqual(dream_candidates(self.connection, "user-1"), [])

    def test_user_cannot_approve_another_users_episode(self):
        episode_id = record_episode(
            self.connection, "user-1", "writing_style", "concise", explicit=True
        )
        with self.assertRaises(ValueError):
            approve_dream_candidate(self.connection, "user-2", episode_id)


if __name__ == "__main__":
    unittest.main()
