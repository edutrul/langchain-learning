"""Configurable alert policy; missing quality is not a perfect score."""
from dataclasses import dataclass

@dataclass(frozen=True)
class AlertThresholds:
    max_error_rate: float = 0.1
    max_p95_latency_ms: float = 1000
    min_quality_coverage: float = 0.9
    min_grounding_pass_rate: float = 0.95

def alerts(metrics, thresholds=None):
    thresholds = thresholds or AlertThresholds()
    if metrics["requests"] == 0:
        return ["No requests: metrics unavailable"]
    messages = []
    rules = [
        ("error_rate", thresholds.max_error_rate, "max"),
        ("p95_latency_ms", thresholds.max_p95_latency_ms, "max"),
        ("quality_coverage", thresholds.min_quality_coverage, "min"),
        ("grounding_pass_rate", thresholds.min_grounding_pass_rate, "min"),
    ]
    for metric, threshold, direction in rules:
        value = metrics[metric]
        if value is None:
            messages.append(f"{metric}: unavailable")
        elif (direction == "max" and value > threshold) or (direction == "min" and value < threshold):
            messages.append(f"{metric}: {value:.3f} violates {direction} {threshold}")
    return messages
