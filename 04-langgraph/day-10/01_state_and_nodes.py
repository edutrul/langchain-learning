"""Compare explicit dictionary updates with a compiled two-node graph."""

import os
from typing import TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    number: int
    doubled: int
    answer: str


def double(state: State) -> dict:
    # Return only changed keys. Do not mutate the input dictionary.
    return {"doubled": state["number"] * 2}


def describe(state: State) -> dict:
    return {"answer": f"Double is {state['doubled']}."}


def native(number: int) -> dict:
    state = {"number": number}
    state.update(double(state))
    state.update(describe(state))
    return state


def build_graph():
    builder = StateGraph(State)  # Describes state channels; does not execute.
    builder.add_node("double", double)
    builder.add_node("describe", describe)
    builder.add_edge(START, "double")
    builder.add_edge("double", "describe")
    builder.add_edge("describe", END)
    return builder.compile()  # Creates an executable Runnable.


def main():
    print("Input:", {"number": 6})
    expected = native(6)
    result = build_graph().invoke({"number": 6})
    print("Native:", expected)
    print("Graph:", result)
    assert result == expected


if __name__ == "__main__":
    main()
