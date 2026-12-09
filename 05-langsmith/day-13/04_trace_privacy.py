"""Allowlist trace fields without changing the function's actual result."""

from contextlib import closing
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith import Client, trace, traceable, tracing_context
from langsmith.schemas import LangSmithInfo


def safe_inputs(inputs: dict) -> dict:
    # Only product leaves the application boundary; omit free text and identifiers.
    return {"product": inputs["request"]["product"]}


def safe_outputs(output: dict) -> dict:
    return {"status": output["status"]}


@traceable(name="private-support-step", process_inputs=safe_inputs, process_outputs=safe_outputs)
def respond(request: dict) -> dict:
    return {"status": "ready", "message": f"Reply prepared for {request['email']}"}


def run_demo():
    request = {"product": "Alpha", "email": "learner@example.invalid",
               "notes": "Synthetic private note"}
    with closing(Client(api_url="http://127.0.0.1:1", api_key="local-only",
                        auto_batch_tracing=False, info=LangSmithInfo())) as client:
        with tracing_context(enabled="local", client=client, project_name="learning-local"):
            # Do not copy the unfiltered request into root inputs or metadata.
            with trace("privacy-boundary", inputs={"fixture": "synthetic"}) as root:
                actual = respond(request)
                root.end(outputs={"status": actual["status"]})
    return actual, root


def main():
    actual, root = run_demo()
    child = root.child_runs[0]
    print("Actual result still contains recipient:", "learner@example.invalid" in actual["message"])
    print("Recorded child inputs:", child.inputs)
    print("Recorded child outputs:", child.outputs)
    print("Cloud upload: disabled")


if __name__ == "__main__":
    main()
