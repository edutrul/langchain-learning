"""Use LangSmith's stable RunEvaluator contract without an upload runner."""

from datetime import datetime, timezone
import os
from uuid import uuid4

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith.schemas import Run

from evaluators import exact_answer
from lab_data import sdk_examples, target


def evaluate_target(broken=False, split="regression") -> list[dict]:
    rows = []
    for example in sdk_examples(split):
        started = datetime.now(timezone.utc)
        prediction = target(example.inputs, broken=broken)
        run_id = uuid4()
        run = Run(id=run_id, name="support-target", run_type="chain", inputs=example.inputs,
                  outputs=prediction, start_time=started, end_time=datetime.now(timezone.utc),
                  trace_id=run_id)
        result = exact_answer.evaluate_run(run, example)
        rows.append({"case_id": example.metadata["case_id"], "score": result.score})
    return rows


def main():
    for broken in [False, True]:
        rows = evaluate_target(broken)
        print("Version:", "broken-candidate" if broken else "baseline")
        for row in rows:
            print(row["case_id"], "exact_answer:", row["score"])
        print("Mean:", sum(row["score"] for row in rows) / len(rows))


if __name__ == "__main__":
    main()
