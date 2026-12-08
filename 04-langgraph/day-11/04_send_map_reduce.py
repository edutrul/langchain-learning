"""Create one worker invocation per item, with worker-specific input."""

import operator
import os
from typing import Annotated, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class State(TypedDict):
    numbers: list[int]
    results: Annotated[list[dict[str, int]], operator.add]
    total: int


class WorkerState(TypedDict):
    number: int


def dispatch(state: State) -> list[Send] | str:
    # Empty input still reaches the aggregation node and returns zero.
    if not state["numbers"]:
        return "combine"
    return [Send("square", {"number": number}) for number in state["numbers"]]


def square(state: WorkerState) -> dict:
    return {"results": [{"number": state["number"], "square": state["number"] ** 2}]}


def combine(state: State) -> dict:
    return {"total": sum(row["square"] for row in state["results"])}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("square", square)
    builder.add_node("combine", combine)
    builder.add_conditional_edges(START, dispatch)
    builder.add_edge("square", "combine")
    builder.add_edge("combine", END)
    return builder.compile()


def main():
    for numbers in [[2, 3, 4], []]:
        result = build_graph().invoke({"numbers": numbers, "results": []})
        print("Numbers:", numbers)
        print("Results:", sorted(result["results"], key=lambda row: row["number"]))
        print("Sum of squares:", result["total"])
        assert result["total"] == sum(number ** 2 for number in numbers)


if __name__ == "__main__":
    main()
