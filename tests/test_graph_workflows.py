"""Deterministic graph contracts, including real cross-process SQLite recovery."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import TypedDict
import unittest

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.errors import GraphRecursionError, InvalidUpdateError
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command


ROOT = Path(__file__).resolve().parents[1]


def load(day, filename):
    name = "graph_" + day.replace("-", "_") + filename.removesuffix(".py")
    spec = importlib.util.spec_from_file_location(name, ROOT / "04-langgraph" / day / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


basic = load("day-10", "01_state_and_nodes.py")
conditional = load("day-10", "02_conditional_edges.py")
streaming = load("day-10", "03_stream_updates.py")
parallel = load("day-11", "01_reducers_and_parallel.py")
loop = load("day-11", "02_bounded_loop.py")
command = load("day-11", "03_command_routing.py")
fanout = load("day-11", "04_send_map_reduce.py")
subgraphs = load("day-11", "05_subgraphs_and_supervisor.py")
agent = load("day-11", "06_graph_agent.py")
memory = load("day-12", "01_thread_memory.py")
stores = load("day-12", "02_cross_thread_store.py")
approval = load("day-12", "03_interrupt_and_resume.py")


class GraphWorkflowTests(unittest.TestCase):
    def test_partial_updates_preserve_input_and_match_native(self):
        for number in [0, -4, 6]:
            initial = {"number": number}
            result = basic.build_graph().invoke(initial)
            self.assertEqual(result, basic.native(number))
            self.assertEqual(initial, {"number": number})

    def test_both_conditional_routes(self):
        for question in ["EXPORT", "price?"]:
            self.assertEqual(conditional.build_graph().invoke({"question": question}),
                             conditional.native(question))

    def test_stream_updates_are_partial_and_values_accumulate(self):
        graph = streaming.build_graph()
        initial = {"text": "  two words  "}
        updates = list(graph.stream(initial, stream_mode="updates"))
        self.assertEqual(updates, [{"clean": {"text": "two words"}}, {"count": {"count": 2}}])
        values = list(graph.stream(initial, stream_mode="values"))
        self.assertEqual(values[-1], {"text": "two words", "count": 2})

    def test_parallel_reducer_and_join_run_once(self):
        graph = parallel.build_graph()
        events = list(graph.stream({"number": 4, "results": []}, stream_mode="updates"))
        summaries = [event["summarize"] for event in events if "summarize" in event]
        self.assertEqual(summaries, [{"summary": "double=8; square=16"}])

    def test_parallel_writes_without_reducer_are_rejected(self):
        class State(TypedDict):
            value: int

        builder = StateGraph(State)
        builder.add_node("a", lambda state: {"value": 1})
        builder.add_node("b", lambda state: {"value": 2})
        for name in ["a", "b"]:
            builder.add_edge(START, name)
            builder.add_edge(name, END)
        with self.assertRaises(InvalidUpdateError):
            builder.compile().invoke({"value": 0})

    def test_loop_reaches_target_or_budget_and_handles_zero_work(self):
        for target, budget, value, attempts, status in [
            (3, 4, 3, 3, "reached"), (20, 4, 4, 4, "budget_exhausted"),
            (3, 0, 0, 0, "budget_exhausted"), (0, 4, 0, 0, "reached"),
        ]:
            with self.subTest(target=target, budget=budget):
                initial = {"value": 0, "target": target, "attempts": 0, "max_attempts": budget}
                result = loop.build_graph().invoke(initial)
                self.assertEqual((result["value"], result["attempts"], result["status"]),
                                 (value, attempts, status))
                self.assertEqual(result, loop.native(initial))

    def test_framework_recursion_guard_is_separate_from_budget(self):
        with self.assertRaises(GraphRecursionError):
            loop.build_graph().invoke(
                {"value": 0, "target": 100, "attempts": 0, "max_attempts": 100},
                {"recursion_limit": 2},
            )

    def test_command_updates_category_before_selected_node(self):
        for amount, category in [(99, "small"), (100, "large")]:
            result = command.build_graph().invoke({"amount": amount})
            self.assertEqual(result["category"], category)
            self.assertTrue(result["answer"].startswith(category + ":"))

    def test_send_aggregates_duplicates_and_empty_input_once(self):
        for numbers in [[2, 3, 4], [2, 2], []]:
            with self.subTest(numbers=numbers):
                graph = fanout.build_graph()
                initial = {"numbers": numbers, "results": []}
                result = graph.invoke(initial)
                self.assertEqual(len(result["results"]), len(numbers))
                self.assertEqual(result["total"], sum(n ** 2 for n in numbers))
                events = list(graph.stream(initial, stream_mode="updates"))
                self.assertEqual(sum("combine" in event for event in events), 1)

    def test_subgraph_maps_schema_without_leaking_private_keys(self):
        result = subgraphs.build_graph().invoke({"question": " EXPORT Alpha "})
        self.assertEqual(set(result), {"question", "answer"})
        self.assertEqual(result["answer"], "Alpha export guide for: export alpha")
        fallback = subgraphs.build_graph().invoke({"question": "Billing?"})
        self.assertIn("No specialist", fallback["answer"])

    def test_agent_cycle_preserves_tool_call_id_and_stops(self):
        result = agent.build_graph().invoke({"messages": [HumanMessage(content="7+8?")]})
        messages = result["messages"]
        self.assertEqual([message.type for message in messages], ["human", "ai", "tool", "ai"])
        self.assertEqual(messages[2].tool_call_id, "sum1")
        self.assertEqual(messages[2].content, "15")
        self.assertEqual(messages[-1].tool_calls, [])

    def test_messages_reducer_replaces_same_id(self):
        from langgraph.graph.message import add_messages

        original = AIMessage(content="old", id="same")
        edited = AIMessage(content="new", id="same")
        self.assertEqual([m.content for m in add_messages([original], [edited])], ["new"])

    def test_threads_isolate_history_and_snapshots(self):
        graph = memory.build_graph()
        alpha = {"configurable": {"thread_id": "alpha"}}
        beta = {"configurable": {"thread_id": "beta"}}
        graph.invoke({"messages": [HumanMessage(content="one")]}, alpha)
        result = graph.invoke({"messages": [HumanMessage(content="two")]}, alpha)
        self.assertEqual(result["messages"][-1].content, "Human turns in this thread: 2")
        other = graph.invoke({"messages": [HumanMessage(content="one")]}, beta)
        self.assertEqual(len(other["messages"]), 2)
        snapshot = graph.get_state(alpha)
        self.assertEqual(snapshot.next, ())
        self.assertEqual(len(snapshot.values["messages"]), 4)
        self.assertTrue(snapshot.config["configurable"]["checkpoint_id"])
        self.assertGreater(len(list(graph.get_state_history(alpha))), 1)
        self.assertEqual(memory.build_graph().get_state(alpha).values, {})

    def test_store_shares_user_preference_across_threads_and_scopes_other_user(self):
        store = InMemoryStore()
        store.put(("preferences", "learner"), "style", {"style": "concise"})
        graph = stores.build_graph(store)
        for thread, user, expected in [("a", "learner", "concise"),
                                       ("b", "learner", "concise"), ("c", "other", "default")]:
            result = graph.invoke({"question": "Nodes?"},
                                  {"configurable": {"thread_id": thread}},
                                  context=stores.UserContext(user_id=user))
            self.assertIn(f"Style={expected};", result["answer"])

    def test_approval_pauses_before_effect_and_restarts_review_on_resume(self):
        for decision, status, expected_writes in [("reject", "rejected", []),
                                                  ("approve", "created", ["Demo"])]:
            with self.subTest(decision=decision):
                writes, visits = [], []
                graph = approval.build_graph(writes, visits)
                config = {"configurable": {"thread_id": decision}}
                paused = graph.invoke({"title": "Demo"}, config)
                self.assertEqual(paused["__interrupt__"][0].value["title"], "Demo")
                self.assertEqual(graph.get_state(config).next, ("review",))
                self.assertEqual(writes, [])
                result = graph.invoke(Command(resume=decision), config)
                self.assertEqual(result["status"], status)
                self.assertEqual(writes, expected_writes)
                self.assertEqual(len(visits), 2)
                self.assertEqual(graph.get_state(config).next, ())

    def test_invalid_approval_value_never_writes(self):
        writes, visits = [], []
        graph = approval.build_graph(writes, visits)
        config = {"configurable": {"thread_id": "invalid"}}
        graph.invoke({"title": "Demo"}, config)
        with self.assertRaisesRegex(ValueError, "Decision must"):
            graph.invoke(Command(resume="unexpected"), config)
        self.assertEqual(writes, [])

    def test_sqlite_default_demo_runs_from_any_directory_and_is_repeatable(self):
        script = ROOT / "04-langgraph/day-12/04_sqlite_recovery.py"
        with tempfile.TemporaryDirectory() as directory:
            for _ in range(2):
                result = subprocess.run([sys.executable, str(script)], cwd=directory,
                                        capture_output=True, text=True, check=True, timeout=30)
                self.assertIn("--- START (separate process) ---", result.stdout)
                self.assertIn("--- INSPECT (separate process) ---", result.stdout)
                self.assertIn("--- RESUME (separate process) ---", result.stdout)
                self.assertEqual(result.stdout.count("Receipt task executed"), 1)
                self.assertIn("Receipt: receipt:ALPHA EXPORT", result.stdout)
                self.assertTrue(result.stdout.rstrip().endswith("Pending nodes: ()"))
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_sqlite_recovers_across_processes_and_reuses_completed_task(self):
        script = ROOT / "04-langgraph/day-12/04_sqlite_recovery.py"
        with tempfile.TemporaryDirectory() as directory:
            db = str(Path(directory) / "checkpoints.sqlite")

            def run(mode):
                return subprocess.run([sys.executable, str(script), mode, "--db", db],
                                      capture_output=True, text=True, check=True, timeout=30).stdout

            started = run("start")
            self.assertIn("Draft node executed", started)
            self.assertIn("Receipt task executed", started)
            self.assertIn("Expected failure:", started)
            self.assertIn("('finish',)", started)
            inspected = run("inspect")
            self.assertIn("ALPHA EXPORT", inspected)
            self.assertIn("('finish',)", inspected)
            self.assertNotIn("node executed", inspected)
            resumed = run("resume")
            self.assertIn("Receipt: receipt:ALPHA EXPORT", resumed)
            self.assertIn("Pending nodes: ()", resumed)
            self.assertNotIn("task executed", resumed)
            self.assertNotIn("node executed", resumed)
            self.assertIn("receipt:ALPHA EXPORT", run("inspect"))


if __name__ == "__main__":
    unittest.main()
