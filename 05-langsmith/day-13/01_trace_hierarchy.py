"""Use real LangSmith run trees locally: a root and two child runs."""

from contextlib import closing
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith import Client, trace, traceable, tracing_context
from langsmith.schemas import LangSmithInfo


@traceable(name="lookup-guide", run_type="tool")
def lookup(product: str) -> dict:
    return {"source_id": "alpha-guide", "text": f"{product}: choose Export, then CSV."}


@traceable(name="format-answer", run_type="chain")
def format_answer(document: dict) -> dict:
    return {"answer": document["text"], "source_id": document["source_id"]}


def run_demo():
    # Explicit inert client: no credentials, no remote defaults, no batching thread.
    # Cached info avoids the SDK's automatic server-info discovery at construction.
    with closing(Client(api_url="http://127.0.0.1:1", api_key="local-only",
                        auto_batch_tracing=False, info=LangSmithInfo())) as client:
        with tracing_context(enabled="local", client=client, project_name="learning-local"):
            with trace("support-workflow", inputs={"product": "Alpha"},
                       tags=["day-13"], metadata={"fixture_version": "v1"}) as root:
                result = format_answer(lookup("Alpha"))
                root.end(outputs=result)
    # enabled="local" builds objects in RAM; we never call post() or patch().
    return result, root


def main():
    result, root = run_demo()
    print("Input: Alpha export help")
    print("Answer:", result["answer"])
    print("Root:", root.name, "type:", root.run_type)
    for child in root.child_runs:
        print("Child:", child.name, "type:", child.run_type,
              "same trace:", child.trace_id == root.trace_id,
              "correct parent:", child.parent_run_id == root.id)
    print("Root complete:", root.end_time is not None)


if __name__ == "__main__":
    main()
