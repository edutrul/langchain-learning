"""Explicit opt-in cloud experiments; no uploads unless --cloud is supplied."""
import argparse
from dataclasses import replace
from functools import partial
from uuid import uuid4
from support_app.config import configured
from support_app.observability.tracing import trace_scope
from support_app.workflow.runner import run_graph
from support_app.evaluation.offline import load_examples
from support_app.evaluation.evaluators import exact_answer, evidence_scores
from langsmith import evaluate

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cloud", action="store_true")
    args = parser.parse_args()
    if not args.cloud:
        print("Plan only: use --cloud to upload the six synthetic examples and two experiments.")
        return
    settings = configured(cloud=True)
    examples, digest = load_examples()
    with trace_scope(True) as client:
        dataset = client.create_dataset(dataset_name=f"day15-support-{uuid4().hex[:8]}")
        client.create_examples(dataset_id=dataset.id, examples=[
            {"inputs": example.inputs, "reference_outputs": example.outputs,
             "metadata": example.metadata} for example in examples])
        for broken in [False, True]:
            configuration = replace(settings, regressed=broken)
            # Both runs share the exact dataset and scoring rules.
            target = partial(run_graph, settings=configuration)
            results = evaluate(target, data=dataset.id, evaluators=[exact_answer, evidence_scores],
                               client=client, max_concurrency=0,
                               experiment_prefix="day15-regressed" if broken else "day15-baseline",
                               metadata={"dataset_sha256": digest})
            print("Experiment:", results.experiment_name)

if __name__ == "__main__":
    main()
