"""Evaluate explicit monitoring rules on local synthetic request events."""

import math


EVENTS = [
    {"request_id": "r1", "status": "ok", "latency_ms": 100, "grounding": 1},
    {"request_id": "r2", "status": "ok", "latency_ms": 150, "grounding": None},
    {"request_id": "r3", "status": "error", "latency_ms": 900, "grounding": None},
    {"request_id": "r4", "status": "ok", "latency_ms": 200, "grounding": 0},
    {"request_id": "r5", "status": "ok", "latency_ms": 250, "grounding": 1},
]


def summarize(events: list[dict]) -> dict:
    if not events:
        return {"requests": 0, "error_rate": None, "p95_latency_ms": None,
                "grounding_pass_rate": None, "quality_coverage": None}
    latencies = sorted(event["latency_ms"] for event in events)
    # Nearest-rank percentile: ceil(0.95 * N) - 1 is the zero-based index.
    p95 = latencies[math.ceil(0.95 * len(latencies)) - 1]
    successful = [event for event in events if event["status"] == "ok"]
    assessed = [event for event in successful if event["grounding"] is not None]
    return {"requests": len(events),
            "error_rate": sum(event["status"] == "error" for event in events) / len(events),
            "p95_latency_ms": p95,
            "grounding_pass_rate": sum(event["grounding"] for event in assessed) / len(assessed)
                                  if assessed else None,
            "quality_coverage": len(assessed) / len(successful) if successful else None}


def alerts(metrics: dict) -> list[str]:
    if metrics["requests"] == 0:
        return ["no_data"]
    rules = [("error_rate", lambda value: value > 0.05),
             ("p95_latency_ms", lambda value: value > 500),
             ("grounding_pass_rate", lambda value: value < 0.9),
             ("quality_coverage", lambda value: value < 0.8)]
    return [key for key, violates in rules if metrics[key] is not None and violates(metrics[key])]


def main():
    metrics = summarize(EVENTS)
    print("Synthetic monitoring window:", metrics)
    print("Triggered rules:", alerts(metrics))
    print("Empty window:", summarize([]))
    print("Empty-window alerts:", alerts(summarize([])))


if __name__ == "__main__":
    main()
