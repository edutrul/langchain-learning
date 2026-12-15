"""Integrated graph routing, isolation, persistence and actual process restart."""
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
from common import OfflineCase, DAY
from support_app.config import Settings
from support_app.services.retrieval import ABSTAIN
from support_app.workflow.runner import run_graph, inspect_thread, resume_graph
from support_app.observability.tracing import trace_scope

class GraphTests(OfflineCase):
    def test_local_trace_has_inputs_outputs_duration_and_tool_children(self):
        traces = []
        with trace_scope(False):
            run_graph({"question": "Export Alpha", "product": "alpha"},
                      settings=Settings(db_path=self.db),
                      langsmith_extra={"on_end": traces.append})
        root = traces[0]
        self.assertEqual(root.name, "support-graph")
        self.assertIn("inputs", root.inputs)
        self.assertEqual(root.outputs["answer"], "Choose Export, then CSV.")
        self.assertGreaterEqual(root.end_time, root.start_time)
        def descendants(run):
            return [child for child in run.child_runs] + [
                nested for child in run.child_runs for nested in descendants(child)]
        self.assertTrue(any(child.run_type == "tool" for child in descendants(root)))

    def test_local_trace_records_failure(self):
        traces = []
        with trace_scope(False):
            with self.assertRaisesRegex(RuntimeError, "Controlled failure"):
                run_graph({"question": "Export Alpha", "product": "alpha"},
                          settings=Settings(db_path=self.db, fail_after_generation=True),
                          langsmith_extra={"on_end": traces.append})
        self.assertIn("Controlled failure", traces[0].error)

    def test_success_and_unique_threads(self):
        settings = Settings(db_path=self.db)
        first = run_graph({"question": "Export Alpha", "product": "alpha"}, settings=settings)
        second = run_graph({"question": "Export Beta", "product": "beta"}, settings=settings)
        self.assertNotEqual(first["thread_id"], second["thread_id"])
        self.assertEqual(first["answer"], "Choose Export, then CSV.")
        snapshot = inspect_thread(self.db, first["thread_id"])
        self.assertEqual(snapshot["next"], [])
        self.assertEqual(snapshot["values"]["product"], "alpha")
        self.assertGreaterEqual(snapshot["checkpoint_count"], 5)
        self.assertEqual(inspect_thread(self.db, second["thread_id"])["values"]["product"], "beta")

    def test_unsupported_abstention(self):
        response = run_graph({"question": "What is the price?", "product": "alpha"},
                             settings=Settings(db_path=self.db))
        self.assertEqual(response["answer"], ABSTAIN)
        self.assertEqual(response["retrieved_ids"], [])
        self.assertEqual(response["tool"], "none")

    def test_regression_uses_rejection_edge_and_preserves_candidate(self):
        response = run_graph({"question": "Export Beta", "product": "beta"},
                             settings=Settings(db_path=self.db, regressed=True))
        self.assertEqual(response["answer"], ABSTAIN)
        self.assertFalse(response["validation"]["supported"])
        self.assertEqual(response["candidate"]["citations"][0]["source_id"], "alpha-guide")
        snapshot = inspect_thread(self.db, response["thread_id"])
        self.assertEqual(snapshot["values"]["decision"], "abstained")
        self.assertLess(snapshot["checkpoint_count"], 10)  # No regeneration loop.

    def test_durable_generation_reused_after_node_failure(self):
        journal = str(Path(self.directory.name) / "generation.txt")
        settings = Settings(db_path=self.db, generation_journal=journal,
                            fail_after_generation=True)
        with self.assertRaisesRegex(RuntimeError, "Controlled failure"):
            run_graph({"question": "Export Alpha", "product": "alpha", "thread_id": "recover"},
                      settings=settings)
        self.assertEqual(inspect_thread(self.db, "recover")["next"], ["generate"])
        response = resume_graph(self.db, "recover", replace(settings, fail_after_generation=False))
        self.assertEqual(response["answer"], "Choose Export, then CSV.")
        self.assertEqual(Path(journal).read_text().splitlines(), ["generation executed"])

    def test_restart_in_separate_processes(self):
        # The parent test forbids sockets; each child uses the same explicit
        # local-first configuration and a fresh SQLite file from recovery.py.
        result = subprocess.run([sys.executable, str(DAY / "recovery.py")],
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Generation executions: 1", result.stdout)
        self.assertIn("Pending nodes: ['generate']", result.stdout)
        self.assertNotIn("Failed to", result.stderr)
