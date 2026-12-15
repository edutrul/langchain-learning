"""Metric denominators, alert policies and asynchronous evaluator ownership."""
import asyncio
import threading
from unittest.mock import patch
from common import OfflineCase
from support_app.config import Settings
from support_app.observability.monitoring import summarize
from support_app.observability.alerts import alerts, AlertThresholds
from support_app.evaluation.online import OnlineEvaluator, serve, post_response_score
from support_app.workflow.runner import run_graph

class MonitoringTests(OfflineCase):
    def test_metrics_and_nearest_rank(self):
        events = [{"status": "ok", "latency_ms": n, "grounding": True}
                  for n in range(1, 21)]
        events[0]["status"] = "error"
        events[0]["grounding"] = None
        events[1]["grounding"] = None
        events[2]["grounding"] = False
        metrics = summarize(events)
        self.assertEqual(metrics["p95_latency_ms"], 19)
        self.assertEqual(metrics["error_rate"], 1 / 20)
        self.assertEqual(metrics["quality_coverage"], 18 / 19)
        self.assertEqual(metrics["grounding_pass_rate"], 17 / 18)

    def test_empty_and_unassessed_windows(self):
        self.assertEqual(summarize([])["requests"], 0)
        self.assertIsNone(summarize([])["error_rate"])
        metrics = summarize([{"status": "ok", "latency_ms": 1, "grounding": None}])
        self.assertEqual(metrics["quality_coverage"], 0)
        self.assertIsNone(metrics["grounding_pass_rate"])
        self.assertIn("grounding_pass_rate: unavailable", alerts(metrics))
        self.assertEqual(len(alerts(summarize([]))), 1)

    def test_all_errors_are_not_quality_failures(self):
        metrics = summarize([{"status": "error", "latency_ms": 2, "grounding": None}])
        self.assertEqual(metrics["error_rate"], 1)
        self.assertIsNone(metrics["quality_coverage"])
        self.assertIsNone(metrics["grounding_pass_rate"])

    def test_alert_thresholds(self):
        metrics = {"requests": 1, "error_rate": 0.2, "p95_latency_ms": 2,
                   "quality_coverage": 1, "grounding_pass_rate": 1}
        self.assertEqual(len(alerts(metrics)), 1)
        self.assertEqual(alerts(metrics, AlertThresholds(max_error_rate=0.3)), [])

    def test_delivered_abstention_differs_from_candidate_failure(self):
        response = run_graph({"question": "Export Beta", "product": "beta"},
                             settings=Settings(db_path=self.db, regressed=True))
        self.assertFalse(response["validation"]["supported"])
        self.assertTrue(post_response_score(response, "beta"))

    def test_worker_does_not_delay_response_and_drains(self):
        release = threading.Event()
        def slow_judge(*args):
            release.wait(timeout=3)
            return True

        async def exercise():
            with patch("support_app.evaluation.online.post_response_score", side_effect=slow_judge):
                async with OnlineEvaluator() as monitor:
                    response = await asyncio.wait_for(serve(
                        {"question": "Export Alpha", "product": "alpha"},
                        Settings(db_path=self.db), monitor), timeout=2)
                    self.assertEqual(response["status"], "answered")
                    self.assertIsNone(monitor.events[0]["grounding"])
                    release.set()
                self.assertTrue(monitor.events[0]["grounding"])
                self.assertTrue(monitor.worker.done())
        try:
            asyncio.run(exercise())
        finally:
            release.set()

    def test_evaluator_error_affects_coverage_not_operational_error(self):
        async def exercise():
            with patch("support_app.evaluation.online.post_response_score",
                       side_effect=RuntimeError("controlled judge failure")):
                async with OnlineEvaluator() as monitor:
                    await serve({"question": "Export Alpha", "product": "alpha"},
                                Settings(db_path=self.db), monitor)
                self.assertEqual(summarize(monitor.events)["error_rate"], 0)
                self.assertEqual(summarize(monitor.events)["quality_coverage"], 0)
                self.assertEqual(monitor.events[0]["evaluation_error"], "RuntimeError")
        asyncio.run(exercise())

    def test_queue_overflow_drops_assessment_without_blocking(self):
        monitor = OnlineEvaluator(capacity=1)
        first = {"grounding": None}
        second = {"grounding": None}
        monitor.submit(first, {}, "alpha")
        monitor.submit(second, {}, "beta")
        self.assertIn("queue full", second["evaluation_error"])
