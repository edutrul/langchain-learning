"""Fan out, combine concurrent writes with a reducer, then join once."""

import operator
import os
from typing import Annotated, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    number: int
    results: Annotated[list[str], operator.add]
    summary: str


def double(state: State) -> dict:
    return {"results": [f"double={state['number'] * 2}"]}


def square(state: State) -> dict:
    return {"results": [f"square={state['number'] ** 2}"]}


def summarize(state: State) -> dict:
    # Sorting makes presentation independent of worker completion order.
    return {"summary": "; ".join(sorted(state["results"]))}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("double", double)
    builder.add_node("square", square)
    builder.add_node("summarize", summarize)
    builder.add_edge(START, "double")
    builder.add_edge(START, "square")
    builder.add_edge(["double", "square"], "summarize")  # Wait for BOTH.
    builder.add_edge("summarize", END)
    return builder.compile()


def main():
    initial = {"number": 4, "results": []}
    print("Initial state:", initial)
    first = double(initial)
    second = square(initial)
    print("first...: ", first)
    print("second..: ", second)
    native = first["results"] + second["results"]
    print("native...: ", native)
    print("it is the same as first['results'] + second['results')")
    print(first["results"] + second["results"])
    print("it is the same as using operator.add(first['results'], second['results')")
    print(operator.add(first["results"], second["results"]))
    print("")

    result = build_graph().invoke(initial)
    print("Input:", initial)
    print("Native combined:", sorted(native))
    print("Graph summary:", result["summary"])
    assert sorted(result["results"]) == sorted(native)


if __name__ == "__main__":
    main()
