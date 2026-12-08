"""Prepare a synthetic hosted dataset/experiment; default is a local plan only."""

import argparse
from contextlib import closing
import os
from uuid import uuid4

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith import Client, evaluate, tracing_context

from evaluators import exact_answer
from lab_data import load_dataset, target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upload", action="store_true", help="Create hosted dataset and experiment")
    args = parser.parse_args()
    rows = [row for row in load_dataset()["examples"] if row["split"] == "regression"]
    if not args.upload:
        print(f"Plan: {len(rows)} synthetic regression examples, one deterministic target, one evaluator.")
        print("Cloud upload disabled. --upload is reserved for an approved cloud session.")
        return
    key = os.getenv("LANGSMITH_API_KEY")
    if not key:
        parser.error("LANGSMITH_API_KEY must be supplied securely for --upload.")
    endpoint = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
    with closing(Client(api_key=key, api_url=endpoint, auto_batch_tracing=False)) as client:
        dataset = client.create_dataset(
            dataset_name=f"learning-support-v1-{uuid4().hex[:8]}",
            description="Synthetic Day 14 regression fixture; no private data.",
        )
        client.create_examples(dataset_id=dataset.id, examples=[
            {"inputs": row["inputs"], "reference_outputs": row["outputs"],
             "metadata": {"case_id": row["id"], "version": "support-v1"}}
            for row in rows
        ])
        with tracing_context(enabled=True, client=client):
            results = evaluate(target, data=dataset.id, evaluators=[exact_answer], client=client,
                               experiment_prefix="learning-baseline", max_concurrency=0,
                               metadata={"fixture_version": "support-v1"})
        print("Created synthetic dataset:", dataset.name)
        print("Experiment:", results.experiment_name)


if __name__ == "__main__":
    main()
