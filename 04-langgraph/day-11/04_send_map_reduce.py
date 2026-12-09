"""
Dynamic fan-out using Send in LangGraph.

PURPOSE:
Execute the same worker node multiple times with different inputs,
combine its outputs using a reducer, and aggregate the results.

ARCHITECTURAL PATTERNS:
- Map-Reduce: Distribute work across multiple workers (map),
  then combine their results into a final output (reduce).
- Orchestrator-Worker: An orchestrator distributes individual
  tasks to specialized workers.

KEY CONCEPTS:
- Send: Schedule a node invocation with worker-specific input.
- Command: Update the shared state and dynamically select
  the next node.
- Dynamic fan-out: Determine the number of workers at runtime.
- Reducer: Combine worker outputs into the shared state.
- Fan-in: Bring worker results together for aggregation.

COMMAND VS SEND:
Command is like a managerial instruction.
Send is like an individual work assignment.

Command can also contain Send objects in its goto parameter,
allowing shared state updates and individual task assignments.

WORKFLOW:

                 START
                   |
               dispatch()
                   |
        +----------+----------+
        |          |          |
     square(2)  square(3)  square(4)
        |          |          |
        +----------+----------+
                   |
                Reducer
                   |
                combine
                   |
                  END

REAL-WORLD AI EXAMPLE:
An orchestrator distributes documents to individual workers.
Each worker analyzes its assigned document independently.
The results are combined into a final report.

Workers receive only the input required for their task,
promoting separation of concerns.
"""

import operator
import os
from typing import Annotated, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


# Shared graph state.
class State(TypedDict):
    numbers: list[int]

    # Reducer: concatenate the results returned by all workers.
    results: Annotated[list[dict[str, int]], operator.add]

    total: int


# Worker-specific input, rather than the entire shared state.
class WorkerState(TypedDict):
    number: int


def dispatch(state: State) -> list[Send] | str:
    # Handle empty input by routing directly to aggregation.
    if not state["numbers"]:
        return "combine"

    # Dynamic fan-out (MAP):
    # Create one worker invocation per number.
    # Send(destination_node, worker_input).
    return [
        Send("square", {"number": number})
        for number in state["numbers"]
    ]


def square(state: WorkerState) -> dict:
    # Individual worker: process only its assigned input.
    # The returned results contribute to the shared graph state.
    return {
        "results": [
            {
                "number": state["number"],
                "square": state["number"] ** 2,
            }
        ]
    }


def combine(state: State) -> dict:
    # Aggregation (REDUCE):
    # Calculate the total from the accumulated worker results.
    return {
        "total": sum(row["square"] for row in state["results"])
    }


def build_graph():
    builder = StateGraph(State)

    builder.add_node("square", square)
    builder.add_node("combine", combine)

    # Dynamic routing using Send instead of fixed parallel edges.
    builder.add_conditional_edges(START, dispatch)

    # Fan-in: aggregate after the worker execution step.
    builder.add_edge("square", "combine")
    builder.add_edge("combine", END)

    return builder.compile()


def main():
    graph = build_graph()

    for numbers in [[2, 3, 4], []]:

        initial = {"numbers": numbers, "results": []}
        result = graph.invoke(initial)

        print("Numbers:", numbers)
        print(
            "Results:",
            sorted(result["results"], key=lambda row: row["number"]),
        )
        print("Sum of squares:", result["total"])

        # Compare against native Python.
        assert result["total"] == sum(
            number ** 2 for number in numbers
        )

        # Observe the complete accumulated state.
        print("\nGraph -- using stream_mode='values':")

        for state in graph.stream(initial, stream_mode="values"):
            print("State:", state)

        # Observe individual worker outputs.
        print("\nGraph -- using stream_mode='updates':")

        for update in graph.stream(initial, stream_mode="updates"):
            print("Update:", update)

        print()


if __name__ == "__main__":
    main()