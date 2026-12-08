"""Inspect a versioned local dataset using LangSmith Example objects."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from lab_data import load_dataset, sdk_examples


def main():
    data = load_dataset()
    print("Dataset:", data["version"])
    for split in ["regression", "holdout"]:
        examples = sdk_examples(split)
        print("Split:", split, "Examples:", len(examples))
        for example in examples:
            print(example.metadata["case_id"], "input:", example.inputs,
                  "expected tool:", example.outputs["tool"])
    print("Expected output:", sdk_examples()[0].outputs)
    print("Cloud dataset created: no")


if __name__ == "__main__":
    main()
