"""
LangSmith — Tracing and Observability.

PURPOSE:
Instrument Python functions and inspect their execution hierarchy,
inputs, outputs, errors and performance without using a remote server.

KEY CONCEPTS:
- Observability: Understand what happens inside an application.
- Instrumentation: Add mechanisms to collect execution information.
- Tracing: Record the execution of related operations.
- Trace: The complete execution of a workflow.
- Run: An individual recorded operation.
- Root Run: The top-level operation.
- Child Run: An operation executed within another run.
- RunTree: The hierarchical structure of recorded runs.

IDENTIFIERS:
- id: Unique identifier of an individual run.
- trace_id: Shared identifier across all runs in the same trace.
- parent_run_id: Identifier of the immediate parent run.

PYTHON API:
- Client(): Configures LangSmith connectivity.
- closing(): Automatically calls client.close() on exit.
- tracing_context(): Defines the tracing configuration and scope.
- trace(): Explicitly creates a run.
- @traceable: Automatically instruments a function.
- root.end(): Records completion and outputs.
- root.child_runs: Provides access to child runs.

LOCAL VS PRODUCTION:
This exercise uses an inert client and enabled="local" to build
RunTree objects in RAM without uploading traces.

In production, the client typically uses a valid LangSmith API URL,
authentication credentials and remote tracing enabled.

ECOSYSTEM:
- LangChain: AI components.
- LangGraph: Workflow orchestration.
- LangSmith: Observability and evaluation.
"""

from contextlib import closing
import os
import time

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langsmith import Client, trace, traceable, tracing_context
from langsmith.schemas import LangSmithInfo


@traceable(name="lookup-guide", run_type="tool")
def lookup(product: str) -> dict:
    # Simulate the latency of a retrieval operation.
    time.sleep(3)

    return {
        "source_id": "alpha-guide",
        "text": f"{product}: choose Export, then CSV.",
    }


@traceable(name="format-answer", run_type="chain")
def format_answer(document: dict) -> dict:
    return {
        "answer": document["text"],
        "source_id": document["source_id"],
    }


def run_demo():
    # Inert client: dummy credentials and a non-service local endpoint.
    # Cached server info avoids automatic server-info discovery.
    # closing() ensures automatic client resource cleanup.
    with closing(
        Client(
            api_url="http://127.0.0.1:1",
            api_key="local-only",
            auto_batch_tracing=False,
            info=LangSmithInfo(),
        )
    ) as client:

        # Enable local tracing without uploading runs.
        with tracing_context(
            enabled="local",
            client=client,
            project_name="learning-local",
        ):

            # Create the root run. Inputs are recorded metadata,
            # not arguments automatically passed to functions.
            with trace(
                "support-workflow",
                inputs={"product": "Alpha"},
                tags=["day-13"],
                metadata={"fixture_version": "v1"},
            ) as root:

                # Both decorated functions become child runs.
                result = format_answer(lookup("Alpha"))

                # Record the root run's final output.
                root.end(outputs=result)

    # Return the application result and its execution trace.
    return result, root


def main():
    result, root = run_demo()

    print("\n==== APPLICATION OUTPUT ====")

    print("Input: Alpha export help")
    print("Answer:", result["answer"])
    print("Source id:", result["source_id"])

    print("\n==== TRACE HIERARCHY ====")

    print("Root:", root.name, "type:", root.run_type)
    print("Root ID:", root.id)
    print("Root trace ID:", root.trace_id)
    print("Child runs:", root.child_runs)

    # Verify that each child belongs to the same trace and parent.
    for child in root.child_runs:
        print("\nChild:", child.name)
        print("Type:", child.run_type)
        print("Same trace:", child.trace_id == root.trace_id)
        print("Correct parent:", child.parent_run_id == root.id)
        print("Child trace ID:", child.trace_id)
        print("Root trace ID:", root.trace_id)

    print("\nRoot complete:", root.end_time is not None)

    print("\n==== LANGSMITH OBSERVABILITY REPORT ====")

    # Inspect execution details and performance for each child run.
    for child in root.child_runs:
        print("\nRun:", child.name)
        print("ID:", child.id)
        print("Inputs:", child.inputs)
        print("Outputs:", child.outputs)
        print("Start:", child.start_time)
        print("End:", child.end_time)
        print("Error:", child.error)

        # Calculate latency from recorded timestamps.
        duration = child.end_time - child.start_time

        print("Duration:", duration.total_seconds(), "seconds")


if __name__ == "__main__":
    main()