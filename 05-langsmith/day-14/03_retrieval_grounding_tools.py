"""Score distinct retrieval, attribution, extractive support and tool contracts."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from evaluators import score_evidence
from lab_data import sdk_examples, target


def main():
    for example in sdk_examples():
        prediction = target(example.inputs)
        scores = score_evidence(prediction, example.outputs, example.inputs["product"])
        print("Case:", example.metadata["case_id"], "Scores:", scores)
    beta = sdk_examples()[2]
    print("Wrong-product candidate:", score_evidence(target(beta.inputs, broken=True),
          beta.outputs, beta.inputs["product"]))


if __name__ == "__main__":
    main()
