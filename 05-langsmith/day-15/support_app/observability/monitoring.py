"""Request-level aggregates: operational failures and quality failures differ."""
import math

def summarize(events):
    if not events:
        return {"requests": 0, "error_rate": None, "p95_latency_ms": None,
                "grounding_pass_rate": None, "quality_coverage": None}
    latencies = sorted(event["latency_ms"] for event in events)
    p95 = latencies[math.ceil(0.95 * len(latencies)) - 1]
    successful = [event for event in events if event["status"] == "ok"]
    assessed = [event for event in successful if event["grounding"] is not None]
    return {
        "requests": len(events),
        "error_rate": sum(event["status"] == "error" for event in events) / len(events),
        "p95_latency_ms": p95,
        "grounding_pass_rate": (sum(event["grounding"] for event in assessed) / len(assessed)
                               if assessed else None),
        "quality_coverage": len(assessed) / len(successful) if successful else None,
    }
