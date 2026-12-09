"""A local release gate fails a deliberately regressed candidate."""

import argparse
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from evaluators import score_evidence
from lab_data import sdk_examples, target


def gate(broken=False) -> list[str]:
    failures = []
    for example in sdk_examples("regression"):
        prediction = target(example.inputs, broken=broken)
        scores = score_evidence(prediction, example.outputs, example.inputs["product"])
        passed = (prediction["answer"] == example.outputs["answer"]
                  and all(scores[key] == 1 for key in ["extractive_groundedness",
                                                      "source_set_match", "tool_selection"]))
        if not passed:
            failures.append(example.metadata["case_id"])
    return failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", choices=["baseline", "broken"], default="baseline")
    args = parser.parse_args()
    failures = gate(broken=args.candidate == "broken")
    print("Candidate:", args.candidate, "Failed cases:", failures)
    print("Release gate:", "FAIL" if failures else "PASS")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
