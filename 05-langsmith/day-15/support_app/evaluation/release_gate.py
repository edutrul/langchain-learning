"""CI-friendly acceptance policy, independent from the metric implementation."""
from dataclasses import dataclass, field
from support_app.evaluation.offline import METRICS

@dataclass(frozen=True)
class Thresholds:
    minimum_means: dict[str, float] = field(default_factory=lambda: {
        metric: 1.0 for metric in METRICS})
    required_exact_cases: tuple[str, ...] = ("beta-export", "unsupported-price")

def assess(report, thresholds=None):
    thresholds = thresholds or Thresholds()
    violations = []
    if not report["rows"]:
        violations.append("No evaluated cases")
    for row in report["rows"]:
        if row["error"] or row.get("evaluator_errors"):
            violations.append(f"{row['case_id']}: execution/evaluator error")
        if row["scores"].get("exact_answer") is None:
            violations.append(f"{row['case_id']}: exact-answer score missing")
    for metric, count in report["expected_coverage"].items():
        if report["coverage"].get(metric, 0) < count:
            violations.append(f"{metric}: incomplete evaluation coverage")
    for metric, minimum in thresholds.minimum_means.items():
        value = report["means"].get(metric)
        if value is None or value < minimum:
            violations.append(f"{metric}: {value} < required {minimum}")
    cases = {row["case_id"]: row for row in report["rows"]}
    for case_id in thresholds.required_exact_cases:
        if case_id not in cases or cases[case_id]["scores"].get("exact_answer") != 1:
            violations.append(f"{case_id}: critical exact-answer check failed")
    failed_cases = [row["case_id"] for row in report["rows"]
                    if any(score is not None and score < 1
                           for score in row["scores"].values())]
    return {"approved": not violations, "violations": violations, "failed_cases": failed_cases}
