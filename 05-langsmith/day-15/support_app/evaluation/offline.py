"""Offline SDK evaluation and comparable JSON reports; no cloud client by default."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import NAMESPACE_URL, uuid5
from langsmith import evaluate, tracing_context
from langsmith.schemas import Example
from support_app.config import DAY_DIR, Settings
from support_app.observability.tracing import offline_client
from support_app.workflow.runner import run_graph
from support_app.evaluation.evaluators import (
    exact_answer, evidence_scores, score_evidence, make_judge_evaluator,
)

EVALUATOR_VERSION = "day15-extractive-v1"
METRICS = ["exact_answer", "retrieval_recall", "citation_accuracy",
           "extractive_groundedness", "source_set_match", "tool_selection"]

def load_examples():
    data = json.loads((DAY_DIR / "datasets/support-v1.json").read_text())
    # Reuse all six Day 14 cases; retain split metadata rather than silently retune.
    dataset_id = uuid5(NAMESPACE_URL, data["version"])
    examples = [
        Example(id=uuid5(dataset_id, row["id"]), dataset_id=dataset_id,
                inputs=row["inputs"], outputs=row["outputs"],
                metadata={"case_id": row["id"], "split": row["split"]})
        for row in data["examples"]
    ]
    digest = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return examples, digest

def run_evaluation(*, regressed=False, judge=False, model="gemma3:4b"):
    examples, digest = load_examples()
    evaluators = [exact_answer, evidence_scores]
    if judge:
        evaluators.append(make_judge_evaluator(model))
    with TemporaryDirectory(prefix="day15-eval-") as directory:
        settings = Settings(db_path=str(Path(directory) / "eval.sqlite"),
                            regressed=regressed, model=model)
        # Each target call gets a fresh thread; the runner contains no evaluate().
        def target(inputs: dict) -> dict:
            return run_graph(inputs, settings=settings)

        with closing(offline_client()) as client:
            with tracing_context(enabled="local", client=client):
                results = evaluate(
                    target, data=examples, evaluators=evaluators, client=client,
                    upload_results=False, disable_evaluator_tracing=True,
                    max_concurrency=0,
                    experiment_prefix="regressed" if regressed else "baseline",
                )
                rows = []
                for item in results:
                    run, example = item["run"], item["example"]
                    feedback = item["evaluation_results"]["results"]
                    scores = {entry.key: entry.score for entry in feedback}
                    # Preserve explicit N/A for denominator transparency.
                    evidence = score_evidence(run.outputs or {}, example.outputs,
                                              example.inputs["product"])
                    scores.update(evidence)
                    evaluator_errors = [entry.comment for entry in feedback
                                        if entry.extra and entry.extra.get("error")]
                    rows.append({"case_id": example.metadata["case_id"],
                                 "scores": scores, "output": run.outputs,
                                 "error": run.error, "evaluator_errors": evaluator_errors})
    metric_names = METRICS + (["ollama_support"] if judge else [])
    means, coverage = {}, {}
    for name in metric_names:
        values = [row["scores"][name] for row in rows
                  if row["scores"].get(name) is not None]
        means[name] = sum(values) / len(values) if values else None
        coverage[name] = len(values)
    return {
        "candidate": "regressed" if regressed else "baseline",
        "dataset_sha256": digest, "evaluator_version": EVALUATOR_VERSION,
        "generator": "deterministic", "judge": model if judge else None,
        "rows": rows, "means": means, "coverage": coverage,
        "expected_coverage": {
            name: (sum(bool(example.outputs["source_ids"]) for example in examples)
                   if name in {"retrieval_recall", "citation_accuracy"} else len(examples))
            for name in metric_names
        },
    }

def compare(baseline, candidate):
    for key in ["dataset_sha256", "evaluator_version", "generator", "judge"]:
        if baseline[key] != candidate[key]:
            raise ValueError(f"Cannot compare different {key}")
    return {key: candidate["means"][key] - value
            for key, value in baseline["means"].items()
            if value is not None and candidate["means"][key] is not None}
