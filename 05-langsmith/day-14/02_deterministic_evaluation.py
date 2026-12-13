"""Evaluate multiple application versions locally using LangSmith.

Compare actual application outputs against reference examples
without uploading runs or datasets to LangSmith.
"""

from datetime import datetime, timezone
import os
from uuid import uuid4

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith.schemas import Run

from evaluators import exact_answer
from lab_data import sdk_examples, target


def evaluate_target(
    broken=False,
    split="regression"
) -> list[dict]:
    """Evaluate an application version against a dataset."""

    rows = []

    # Load reference test cases as LangSmith Example objects.
    # Each Example contains inputs and expected outputs.
    examples = sdk_examples(split)

    for example in examples:
        started = datetime.now(timezone.utc)

        # Execute the application using the test case inputs.
        # In this exercise, target() simulates a support application.
        prediction = target(example.inputs, broken=broken)

        run_id = uuid4()

        # Run represents what actually happened during execution,
        # including inputs, actual outputs and execution metadata.
        run = Run(
            id=run_id,
            name="support-target",
            run_type="chain",
            inputs=example.inputs,
            outputs=prediction,
            start_time=started,
            end_time=datetime.now(timezone.utc),
            trace_id=run_id
        )

        # Compare the actual outputs (Run) against
        # the expected outputs (Example).
        # exact_answer is our custom LangSmith evaluator.
        result = exact_answer.evaluate_run(run, example)

        # Store the evaluation score for this test case.
        rows.append({
            "case_id": example.metadata["case_id"],
            "score": result.score
        })

    return rows


def main():

    # Compare two versions using the same evaluation dataset.
    # False = baseline; True = intentionally broken candidate.
    for broken in [False, True]:

        rows = evaluate_target(broken)

        print(
            "Version:",
            "broken-candidate" if broken else "baseline"
        )

        for row in rows:
            print(row["case_id"], "exact_answer:", row["score"])

        # Calculate the mean score across all test cases.
        # With binary scores, this represents exact match accuracy.
        print("Mean:", sum(row["score"] for row in rows) / len(rows))


if __name__ == "__main__":
    main()