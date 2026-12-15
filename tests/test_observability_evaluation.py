"""Offline SDK contracts and evaluation failure cases; no hosted service needed."""

from contextlib import ExitStack, redirect_stdout, redirect_stderr
from decimal import Decimal
import importlib.util
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from langchain_core.messages import AIMessage
from pydantic import ValidationError


ROOT = Path(__file__).resolve().parents[1]
PHASE = ROOT / "05-langsmith"
DAY14 = PHASE / "day-14"


def load(day, filename):
    name = "observability_" + day.replace("-", "_") + filename.removesuffix(".py")
    spec = importlib.util.spec_from_file_location(name, PHASE / day / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


hierarchy = load("day-13", "01_trace_hierarchy.py")
inspection = load("day-13", "02_agent_inspection.py")
usage = load("day-13", "03_usage_latency_cost.py")
privacy = load("day-13", "04_trace_privacy.py")
cloud_trace = load("day-13", "05_hosted_trace_opt_in.py")
data = load("day-14", "lab_data.py")
with patch.dict(sys.modules, {"lab_data": data}):
    evaluators = load("day-14", "evaluators.py")
    with patch.dict(sys.modules, {"evaluators": evaluators}):
        evaluation = load("day-14", "02_deterministic_evaluation.py")
        gate = load("day-14", "05_regression_gate.py")
        cloud_evaluation = load("day-14", "07_hosted_experiment_opt_in.py")
judge = load("day-14", "04_local_llm_judge.py")
monitor = load("day-14", "06_production_monitoring.py")


class ObservabilityTests(unittest.TestCase):
    def test_sdk_run_hierarchy_and_completion(self):
        result, root = hierarchy.run_demo()
        self.assertEqual(result["source_id"], "alpha-guide")
        self.assertEqual([child.name for child in root.child_runs], ["lookup-guide", "format-answer"])
        self.assertIsNotNone(root.end_time)
        for child in root.child_runs:
            self.assertEqual(child.parent_run_id, root.id)
            self.assertEqual(child.trace_id, root.trace_id)
            self.assertIsNotNone(child.end_time)
        self.assertEqual(root.outputs, result)

    def test_tool_failure_is_visible_under_successful_agent_root(self):
        for product, failed in [("alpha", False), ("unknown", True)]:
            result, root = inspection.run_demo(product)
            runs = list(inspection.walk(root))
            tools = [run for run in runs if run.run_type == "tool"]
            self.assertEqual(len(tools), 1)
            self.assertEqual(bool(tools[0].error), failed)
            self.assertEqual(sum(run.run_type == "llm" for run in runs), 2)
            self.assertFalse(root.error)
            self.assertEqual(result["messages"][2].tool_call_id, "help1")
            self.assertEqual(result["messages"][2].status, "error" if failed else "success")

    def test_usage_missing_zero_and_explicit_fictional_cost(self):
        missing = usage.usage_summary(AIMessage(content="unknown"))
        self.assertIsNone(missing["total_tokens"])
        self.assertIsNone(missing["estimated_usd"])
        message = AIMessage(content="fixture", usage_metadata={
            "input_tokens": 100, "output_tokens": 20, "total_tokens": 120,
        })
        self.assertIsNone(usage.usage_summary(message)["estimated_usd"])
        self.assertEqual(usage.usage_summary(message, "1", "2")["estimated_usd"], Decimal("0.00014"))
        zero = AIMessage(content="", usage_metadata={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
        self.assertEqual(usage.usage_summary(zero, "1", "2")["estimated_usd"], Decimal(0))

    def test_privacy_processors_preserve_return_and_remove_recorded_recipient(self):
        actual, root = privacy.run_demo()
        self.assertIn("learner@example.invalid", actual["message"])
        child = root.child_runs[0]
        self.assertEqual(child.inputs, {"product": "Alpha"})
        self.assertEqual(child.outputs, {"status": "ready"})
        recorded = json.dumps(root.model_dump(mode="json"))
        self.assertNotIn("learner@example.invalid", recorded)
        self.assertNotIn("Synthetic private note", recorded)
        request = {"request": {"product": "Alpha", "email": "synthetic@example.invalid"}}
        privacy.safe_inputs(request)
        self.assertIn("email", request["request"])

    def test_original_local_default_entrypoints_make_no_network_or_upload_calls(self):
        paths = ["socket.socket.connect", "socket.create_connection", "requests.Session.request",
                 "langsmith.Client.create_run", "langsmith.Client.update_run",
                 "langsmith.Client.create_dataset", "langsmith.Client.create_examples"]
        # Day 14 script 08 was explicitly changed to always upload by the learner.
        # Preserve the no-network contract of the original 12 local examples.
        scripts = (sorted(PHASE.glob("day-13/[0-9]*.py"))
                   + sorted(PHASE.glob("day-14/0[1-7]_*.py")))
        self.assertEqual(len(scripts), 12)
        for script in scripts:
            with self.subTest(script=script.name), ExitStack() as stack:
                mocks = [stack.enter_context(patch(path, side_effect=AssertionError(f"Unexpected call: {path}")))
                         for path in paths]
                stack.enter_context(patch.object(sys, "argv", [str(script)]))
                stack.enter_context(patch.object(sys, "path", [str(script.parent), *sys.path]))
                stack.enter_context(redirect_stdout(io.StringIO()))
                stack.enter_context(redirect_stderr(io.StringIO()))
                try:
                    runpy.run_path(str(script), run_name="__main__")
                except SystemExit as error:
                    self.assertEqual(error.code, 0)
                for mocked in mocks:
                    mocked.assert_not_called()

    def test_hosted_upload_requires_key_before_client_creation(self):
        for module in [cloud_trace, cloud_evaluation]:
            with self.subTest(module=module.__name__), patch.dict("os.environ", {"LANGSMITH_API_KEY": ""}), \
                    patch.object(sys, "argv", ["lesson", "--upload"]), \
                    patch.object(module, "Client") as client, redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as caught:
                    module.main()
                self.assertEqual(caught.exception.code, 2)
                client.assert_not_called()


class EvaluationTests(unittest.TestCase):
    def test_dataset_stable_ids_disjoint_splits_and_reference_contract(self):
        regression = data.sdk_examples("regression")
        holdout = data.sdk_examples("holdout")
        self.assertEqual(len(regression), 4)
        self.assertEqual(len(holdout), 2)
        self.assertEqual([example.id for example in regression], [example.id for example in data.sdk_examples()])
        self.assertFalse({example.id for example in regression} & {example.id for example in holdout})
        for example in regression + holdout:
            prediction = data.target(example.inputs)
            for field in ["answer", "source_ids", "tool"]:
                self.assertEqual(prediction[field], example.outputs[field])

    def test_dataset_rejects_duplicate_ids(self):
        payload = data.load_dataset()
        payload["examples"].append(payload["examples"][0])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text(json.dumps(payload))
            with self.assertRaisesRegex(ValueError, "unique"):
                data.load_dataset(path)

    def test_sdk_evaluator_detects_specific_regression(self):
        baseline = evaluation.evaluate_target()
        broken = evaluation.evaluate_target(broken=True)
        self.assertEqual(sum(row["score"] for row in baseline) / len(baseline), 1)
        self.assertEqual(sum(row["score"] for row in broken) / len(broken), 0.75)
        self.assertEqual([row["case_id"] for row in broken if row["score"] == 0], ["beta-export"])

    def test_evidence_rejects_missing_fabricated_and_unretrieved_quotes(self):
        example = data.sdk_examples()[0]
        for modification in [
            {"citations": []},
            {"citations": [{"source_id": "invented", "quote": "Choose Export, then CSV."}]},
            {"citations": [{"source_id": "alpha-guide", "quote": "Alpha is free."}]},
            {"retrieved_ids": []},
            {"answer": "Choose Export, then CSV. Also, all exports are free."},
        ]:
            prediction = {**data.target(example.inputs), **modification}
            scores = evaluators.score_evidence(prediction, example.outputs, "alpha")
            self.assertEqual(scores["extractive_groundedness"], 0)

    def test_wrong_product_fails_grounding_even_when_tool_name_matches(self):
        example = data.sdk_examples()[2]
        scores = evaluators.score_evidence(data.target(example.inputs, broken=True), example.outputs, "beta")
        self.assertEqual(scores["retrieval_recall"], 0)
        self.assertEqual(scores["citation_accuracy"], 0)
        self.assertEqual(scores["extractive_groundedness"], 0)
        self.assertEqual(scores["tool_selection"], 1)

    def test_no_evidence_case_has_undefined_recall_and_requires_abstention(self):
        example = data.sdk_examples()[3]
        prediction = data.target(example.inputs)
        scores = evaluators.score_evidence(prediction, example.outputs, "alpha")
        self.assertIsNone(scores["retrieval_recall"])
        self.assertIsNone(scores["citation_accuracy"])
        self.assertEqual(scores["extractive_groundedness"], 1)
        prediction["answer"] = "An invented price"
        self.assertEqual(evaluators.score_evidence(prediction, example.outputs, "alpha")["extractive_groundedness"], 0)

    def test_tool_name_error_is_separate_metric(self):
        example = data.sdk_examples()[0]
        prediction = {**data.target(example.inputs), "tool": "delete"}
        scores = evaluators.score_evidence(prediction, example.outputs, "alpha")
        self.assertEqual(scores["tool_selection"], 0)
        self.assertEqual(scores["extractive_groundedness"], 1)

    def test_judge_fixtures_are_validated_and_model_never_receives_expected_label(self):
        for case in judge.CASES:
            self.assertEqual(judge.judge_case(case).supported, case["expected"])
        with self.assertRaises(ValidationError):
            judge.Verdict(supported=True, reason="")

        class CapturingJudge:
            def invoke(self, messages):
                self.payload = json.loads(messages[1].content)
                return judge.Verdict(supported=False, reason="Test double")

        fake = CapturingJudge()
        judge.judge_case(judge.CASES[0], fake)
        self.assertEqual(set(fake.payload), {"evidence", "candidate"})

    def test_release_gate_and_cli_exit_codes(self):
        self.assertEqual(gate.gate(), [])
        self.assertEqual(gate.gate(broken=True), ["beta-export"])
        script = DAY14 / "05_regression_gate.py"
        for candidate, code in [("baseline", 0), ("broken", 1)]:
            result = subprocess.run([sys.executable, str(script), "--candidate", candidate],
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, code, result.stderr)
            self.assertIn("FAIL" if code else "PASS", result.stdout)

    def test_monitoring_denominators_percentile_and_missing_data(self):
        result = monitor.summarize(monitor.EVENTS)
        self.assertEqual(result["requests"], 5)
        self.assertEqual(result["error_rate"], 0.2)
        self.assertEqual(result["p95_latency_ms"], 900)
        self.assertAlmostEqual(result["grounding_pass_rate"], 2 / 3)
        self.assertEqual(result["quality_coverage"], 0.75)
        self.assertEqual(len(monitor.alerts(result)), 4)
        self.assertEqual(monitor.alerts(monitor.summarize([])), ["no_data"])
        unassessed = [{"status": "ok", "latency_ms": 10, "grounding": None}]
        missing = monitor.summarize(unassessed)
        self.assertIsNone(missing["grounding_pass_rate"])
        self.assertEqual(missing["quality_coverage"], 0)
        self.assertEqual(monitor.alerts(missing), ["quality_coverage"])


if __name__ == "__main__":
    unittest.main()
