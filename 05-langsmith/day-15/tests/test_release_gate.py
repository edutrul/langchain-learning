"""Independent CI policy and expected command exit codes."""
from pathlib import Path
import subprocess
import sys
import json
from common import OfflineCase, DAY
from support_app.evaluation.offline import run_evaluation
from support_app.evaluation.release_gate import assess, Thresholds

class GateTests(OfflineCase):
    def test_baseline_approval_and_regression_rejection(self):
        self.assertTrue(assess(run_evaluation())["approved"])
        decision = assess(run_evaluation(regressed=True))
        self.assertFalse(decision["approved"])
        self.assertIn("beta-export", decision["failed_cases"])
        self.assertTrue(any("exact_answer" in item for item in decision["violations"]))

    def test_thresholds_are_independent_and_configurable(self):
        report = run_evaluation(regressed=True)
        relaxed = Thresholds(minimum_means={"exact_answer": 0.8}, required_exact_cases=())
        self.assertTrue(assess(report, relaxed)["approved"])

    def test_missing_and_failed_results_rejected(self):
        report = run_evaluation()
        report["rows"][0]["error"] = "controlled error"
        self.assertFalse(assess(report)["approved"])
        report["rows"] = []
        self.assertFalse(assess(report)["approved"])

    def test_cli_exit_codes_consuming_reports(self):
        for broken, expected in [(False, 0), (True, 1)]:
            report = run_evaluation(regressed=broken)
            path = Path(self.directory.name) / "report.json"
            path.write_text(json.dumps(report, default=str))
            result = subprocess.run([sys.executable, str(DAY / "release_gate.py"),
                                     "--report", str(path)],
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, expected, result.stderr)

    def test_missing_scores_cannot_hide_behind_perfect_mean(self):
        report = run_evaluation()
        report["rows"][0]["scores"].pop("exact_answer")
        report["coverage"]["exact_answer"] -= 1
        decision = assess(report)
        self.assertFalse(decision["approved"])
        self.assertTrue(any("coverage" in item for item in decision["violations"]))
