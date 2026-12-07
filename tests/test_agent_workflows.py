"""Agent orchestration checks with scripted messages and local MCP in memory.

No Ollama, paid API, cloud tracing, external accounts, or real writes.
"""

import importlib.util
from pathlib import Path
import sys
import unittest

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command
from mcp import Client
from pydantic import ValidationError


ROOT = Path(__file__).resolve().parents[1] / "03-agents"


def load(day, filename):
    name = day.replace("-", "_") + filename.removesuffix(".py")
    spec = importlib.util.spec_from_file_location(name, ROOT / day / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


definitions = load("day-07", "01_tool_definition.py")
loop = load("day-07", "04_manual_agent_loop.py")
errors = load("day-09", "01_tool_errors.py")
limits = load("day-09", "02_execution_limits.py")
permissions = load("day-09", "03_permissions_and_injection.py")
approval = load("day-09", "04_human_approval.py")
mcp_server = load("day-09", "05_local_mcp_server.py")


class AgentWorkflowTests(unittest.TestCase):
    def test_tool_validation_and_call_id(self):
        call = {"name": "add", "args": {"a": 2, "b": 3}, "id": "test1", "type": "tool_call"}
        result = definitions.add.invoke(call)
        self.assertIsInstance(result, ToolMessage)
        self.assertEqual(result.tool_call_id, "test1")
        self.assertEqual(result.content, "5")
        with self.assertRaises(ValidationError):
            definitions.add.invoke({"a": "invalid", "b": 3})

    def test_manual_loop_preserves_request_then_result(self):
        request = AIMessage(content="", tool_calls=[
            {"name": "add", "args": {"a": 17, "b": 25}, "id": "sum", "type": "tool_call"},
        ])
        model = FakeMessagesListChatModel(responses=[request, AIMessage(content="42")])
        messages = loop.run_loop(model, [HumanMessage(content="Add these numbers.")])
        self.assertEqual([message.type for message in messages], ["human", "ai", "tool", "ai"])
        self.assertEqual(messages[2].content, "42")
        self.assertEqual(messages[2].tool_call_id, "sum")

    def test_manual_loop_budget_and_unknown_tool(self):
        request = AIMessage(content="", tool_calls=[
            {"name": "forbidden", "args": {}, "id": "bad", "type": "tool_call"},
        ])
        model = FakeMessagesListChatModel(responses=[request])
        messages = [HumanMessage(content="Do something.")]
        with self.assertRaisesRegex(RuntimeError, "budget exhausted"):
            loop.run_loop(model, messages, max_turns=1)
        self.assertEqual(messages[-1].status, "error")
        self.assertEqual(messages[-1].tool_call_id, "bad")

    def test_error_wrapper_returns_matched_error_message(self):
        state = errors.build_agent().invoke({"messages": [{"role": "user", "content": "Divide."}]})
        replies = [message for message in state["messages"] if isinstance(message, ToolMessage)]
        self.assertEqual(len(replies), 1)
        self.assertEqual(replies[0].status, "error")
        self.assertEqual(replies[0].tool_call_id, "bad1")
        self.assertIn("zero", replies[0].content)

    def test_both_execution_budgets_stop_a_loop(self):
        expected = {"model": "ModelCallLimitExceededError", "tool": "ToolCallLimitExceededError"}
        for kind, exception_name in expected.items():
            with self.subTest(kind=kind):
                with self.assertRaises(Exception) as caught:
                    limits.build_agent(kind).invoke({"messages": [
                        {"role": "user", "content": "Ping forever."},
                    ]}, config={"recursion_limit": 20})
                self.assertEqual(type(caught.exception).__name__, exception_name)

    def test_permissions_reject_unknown_tools_and_cross_product_reads(self):
        for name, args in [("delete_records", {}), ("read_note", {"product": "beta"})]:
            reply = permissions.execute_allowed(
                {"name": name, "args": args, "id": "denied", "type": "tool_call"}, {"alpha"},
            )
            self.assertEqual(reply.status, "error")
            self.assertEqual(reply.tool_call_id, "denied")
        allowed = permissions.execute_allowed(
            {"name": "read_note", "args": {"product": "alpha"}, "id": "ok", "type": "tool_call"},
            {"alpha"},
        )
        self.assertEqual(allowed.status, "success")

    def test_approval_is_required_and_rejection_never_writes(self):
        for decision, expected_count in [("reject", 0), ("approve", 1)]:
            with self.subTest(decision=decision):
                writes = []
                agent = approval.build_agent(writes)
                config = {"configurable": {"thread_id": decision}}
                paused = agent.invoke({"messages": [{"role": "user", "content": "Create ticket."}]}, config)
                self.assertTrue(paused["__interrupt__"])
                self.assertEqual(writes, [])
                agent.invoke(Command(resume={"decisions": [{"type": decision}]}), config)
                self.assertEqual(len(writes), expected_count)


class MCPWorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def test_mcp_discovery_call_and_error_contract(self):
        # Real protocol behavior against an in-process server; no open socket.
        async with Client(mcp_server.server) as client:
            listing = await client.list_tools()
            self.assertEqual([tool.name for tool in listing.tools], ["lookup_product"])
            result = await client.call_tool("lookup_product", {"product": "alpha"})
            self.assertFalse(result.is_error)
            self.assertIn("CSV", result.content[0].text)
            invalid = await client.call_tool("lookup_product", {})
            self.assertTrue(invalid.is_error)
            unknown = await client.call_tool("not_registered", {})
            self.assertTrue(unknown.is_error)


if __name__ == "__main__":
    unittest.main()
