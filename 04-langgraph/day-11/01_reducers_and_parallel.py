"""
PURPOSE
-------
Understand parallel execution and state reducers in LangGraph
by comparing native Python orchestration with graph orchestration.

KEY CONCEPTS
------------

1. Fan-out:
   Execute multiple independent branches concurrently.

2. Reducer:
   A function that defines how existing and incoming values
   should be combined for a specific state property.

3. Fan-in:
   Wait for multiple branches to complete before executing
   the next node.

4. Annotated:
   A native Python mechanism for attaching metadata to a type.
   LangGraph uses this metadata to identify the reducer function.

5. operator.add:
   A native Python function equivalent to the + operator.
   When applied to lists, it concatenates their elements.

WORKFLOW
--------

              START
                |
        +-------+-------+
        |               |
      double          square
        |               |
        +-------+-------+
                |
            summarize
                |
               END

Both double and square receive the same initial state.
Their results are combined using the reducer.
The summarize node executes only after both have completed.
"""

import operator
import os
from typing import Annotated, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    number: int

    # REDUCER DEFINITION:
    # list[str] is the expected data type.
    # operator.add is the reducer function attached as metadata.
    #
    # LangGraph uses operator.add to combine existing and incoming
    # values for the results property.
    #
    # Without a reducer, concurrent updates to the same property
    # would produce an InvalidUpdateError.
    results: Annotated[list[str], operator.add]

    summary: str


def double(state: State) -> dict:
    # Return a partial state update.
    # The dictionary key tells LangGraph WHICH property to update.
    # The reducer tells LangGraph HOW to update that property.
    return {"results": [f"double={state['number'] * 2}"]}


def square(state: State) -> dict:
    # Both double and square update the same results property.
    # Each node returns a list compatible with the state annotation.
    return {"results": [f"square={state['number'] ** 2}"]}


def summarize(state: State) -> dict:
    # At this point, both parallel nodes have completed.
    # The results property contains their combined outputs.
    #
    # sorted() makes presentation independent of the ordering
    # of concurrent updates.
    #
    # join() converts the list of strings into a single string,
    # using "; " as the separator.
    return {"summary": "; ".join(sorted(state["results"]))}


def build_graph():
    builder = StateGraph(State)

    # Registering nodes: WHAT operations can be executed.
    builder.add_node("double", double)
    builder.add_node("square", square)
    builder.add_node("summarize", summarize)

    # FAN-OUT:
    # Multiple unconditional outgoing edges from START.
    # Both nodes are scheduled in the same execution step.
    builder.add_edge(START, "double")
    builder.add_edge(START, "square")

    # FAN-IN:
    # Passing a list of source nodes tells LangGraph to wait
    # until ALL specified nodes have completed.
    builder.add_edge(["double", "square"], "summarize")

    # Finish the workflow after summarize executes.
    builder.add_edge("summarize", END)

    # Convert StateGraph into an executable CompiledStateGraph.
    return builder.compile()


def main():
    initial = {"number": 4, "results": []}
    print("Initial state:", initial)

    # ----------------------------------------
    # NATIVE PYTHON ORCHESTRATION
    # ----------------------------------------

    # Execute both functions manually.
    # Unlike the graph, these calls are sequential.
    first = double(initial)
    second = square(initial)

    print("First:", first)
    print("Second:", second)

    # Both functions return dictionaries.
    # We access their results properties to obtain the lists.
    #
    # Python supports list + list, but not dict + dict.
    native = first["results"] + second["results"]

    print("Native:", native)

    # Demonstrate native list concatenation.
    print("Using the + operator:")
    print(first["results"] + second["results"])

    # operator.add is equivalent to the + operator.
    print("Using operator.add:")
    print(operator.add(first["results"], second["results"]))

    print("")

    # ----------------------------------------
    # LANGGRAPH ORCHESTRATION
    # ----------------------------------------

    # LangGraph handles:
    # 1. Scheduling both independent nodes.
    # 2. Combining their results using the reducer.
    # 3. Waiting for both nodes to complete.
    # 4. Executing summarize.
    # 5. Returning the final accumulated state.
    result = build_graph().invoke(initial)

    print("Input:", initial)
    print("Native combined:", sorted(native))
    print("Graph summary:", result["summary"])
    print("Final graph state:", result)

    # Verify that native Python and LangGraph produce
    # equivalent combined results.
    assert sorted(result["results"]) == sorted(native)

    print("\nGraph -- using stream_mode='values':")
    graph = build_graph()

    for state in graph.stream(initial, stream_mode="values"):
        print("State:", state)
        result = state

    print("\nGraph -- using stream_mode='updates':")
    for update in graph.stream(initial, stream_mode="updates"):
        print("Update:", update)

if __name__ == "__main__":
    main()