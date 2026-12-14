"""Local regression evaluation. No human decisions or hosted experiments."""
import json
from collections import defaultdict
from unittest.mock import patch
from contextlib import nullcontext

import workflow
from langgraph.checkpoint.memory import InMemorySaver
from retrieval import ROOT, ROWS

CASES = json.loads((ROOT / "evaluation-v1.json").read_text())
GOLD = {row["id"]: row for row in ROWS}


def inject(fault):
    if fault == "outage":
        return patch("workflow.spij.fetch", side_effect=TimeoutError)
    if not fault:
        return nullcontext()
    original = workflow.scripted

    def corrupt(state):
        answer = original(state)
        if fault == "fabricated":
            answer.citations[0].source_id = "FIXTURE-UNKNOWN"
        elif fault == "wrong topic":
            answer.citations[0].topic = "preventivo"
        else:
            raise ValueError(fault)
        return answer

    return patch("workflow.scripted", corrupt)


def evaluate():
    graph = workflow.build(InMemorySaver())
    scores = defaultdict(list)
    for index, case in enumerate(CASES):
        fault = case.get("fault")
        request = {"question": case["question"], "mode": "offline",
                   "server": "FIXTURE" if fault == "outage" else ""}
        with inject(fault):
            state = graph.invoke(request, {"configurable": {"thread_id": str(index)}})
        scores["route"].append(state["intent"]["route"] == case["route"])
        actual = state["status"]
        scores["status"].append(actual == case["status"])
        if case["status"] == "abstained":
            scores["required abstention"].append(actual == "abstained")
        if "ids" not in case:
            continue
        ids = case["ids"]
        if case["route"] != "legislation":
            ranked = [hit["id"] for hit in state.get("ranking", [])]
            scores["TC top 1"].append(ids[-1] in ranked[:1])
            scores["TC top 3"].append(ids[-1] in ranked)
        scores["retrieval"].append([row["id"] for row in state["evidence"]] == ids)
        draft = state.get("draft", {}).get("citations", [])
        cited = [item["source_id"] for item in draft] == ids
        scores["citation IDs"].append(cited)
        exact = cited and all(c["quote"] == GOLD[c["source_id"]]["quote"] for c in draft)
        scores["quotes"].append(exact)
        supported = exact and all(c["topic"] == GOLD[c["source_id"]]["topic"] for c in draft)
        scores["topic support"].append(supported and actual == "pending")
    return scores


def evaluate_locations():
    """Replay exact-location cases against the locally staged sample."""
    graph = workflow.build(InMemorySaver())
    examples = json.loads((ROOT / "locations-v1.json").read_text())
    scores = defaultdict(list)
    for index, case in enumerate(examples):
        request = {"question": case["phrase"], "lookup": case["family"], "mode": "offline"}
        state = graph.invoke(request, {"configurable": {"thread_id": str(index)}})
        scores["page counts"].append(len(state.get("ranking", [])) == case["pages"])
        if not case["draft"]:
            scores["abstention"].append(state["status"] == "abstained" and
                                        state["reason"].startswith("No exact phrase"))
            continue
        citations = state.get("draft", {}).get("citations", [])
        scores["source IDs"].append([c["source_id"] for c in citations] == case["draft"])
        scores["literal quotes"].append(bool(citations) and all(
            c["quote"] == case["phrase"] for c in citations))
        scores["review pending"].append(bool(state.get("__interrupt__")) and "answer" not in state)
    for name, results in scores.items():
        print(f"{name}: {sum(results)}/{len(results)}")
    if not all(all(results) for results in scores.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    results = evaluate()
    for name, values in results.items():
        print(f"{name}: {sum(values)}/{len(values)}")
    if not all(all(values) for values in results.values()):
        raise SystemExit(1)
