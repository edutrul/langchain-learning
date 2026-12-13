"""Evaluate multiple dimensions of RAG quality locally.

Metrics:
- Retrieval Recall
- Citation Accuracy
- Extractive Groundedness
- Source Set Match
- Tool Selection
"""

import os

# Disable remote tracing to run the evaluation locally.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from evaluators import score_evidence
from lab_data import sdk_examples, target


def main():

    # Iterate over the reference test cases (Ground Truth).
    for example in sdk_examples():

        # Execute the simulated RAG application.
        prediction = target(example.inputs)

        # Compare actual results against expected results
        # using multiple custom evaluation metrics.
        scores = score_evidence(
            prediction,
            example.outputs,
            example.inputs["product"]
        )

        print("Case:", example.metadata["case_id"],
              "Scores:", scores)

    # Simulate a regression where the application
    # retrieves Alpha documentation instead of Beta.
    beta = sdk_examples()[2]

    print(
        "Wrong-product candidate:",
        score_evidence(
            target(beta.inputs, broken=True),
            beta.outputs,
            beta.inputs["product"]
        )
    )


if __name__ == "__main__":
    main()