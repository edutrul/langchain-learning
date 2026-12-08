"""Prepare a synthetic hosted trace; upload requires an explicit --upload.

Default execution does not create a client or contact LangSmith. Hosted execution
is reserved for a later learner-approved cloud session; it is not mentor-run.
"""

import argparse
from contextlib import closing
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith import Client, trace, traceable, tracing_context


@traceable(name="synthetic-export-lookup", run_type="tool")
def lookup(product: str) -> str:
    return f"{product}: choose Export, then CSV."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upload", action="store_true", help="Explicitly enable hosted tracing")
    args = parser.parse_args()
    if not args.upload:
        print("Plan: one synthetic support trace and one child tool run.")
        print("Cloud upload disabled. --upload is reserved for an approved cloud session.")
        return
    key = os.getenv("LANGSMITH_API_KEY")
    if not key:
        parser.error("LANGSMITH_API_KEY must be supplied securely for --upload.")
    endpoint = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
    with closing(Client(api_key=key, api_url=endpoint, auto_batch_tracing=False)) as client:
        with tracing_context(enabled=True, client=client, project_name="langchain-learning-day13"):
            with trace("synthetic-support-demo", inputs={"product": "Alpha"},
                       metadata={"fixture_version": "v1"}, tags=["learning", "synthetic"]) as root:
                result = lookup("Alpha")
                root.end(outputs={"answer": result})
        print("Uploaded synthetic trace ID:", root.id)
        print("Project: langchain-learning-day13")


if __name__ == "__main__":
    main()
