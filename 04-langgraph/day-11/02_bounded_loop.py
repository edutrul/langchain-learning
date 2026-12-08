"""A workflow loop needs a success condition and an explicit work budget."""

import os
from typing import Literal, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    value: int
    target: int
    attempts: int
    max_attempts: int
    status: str


def increment(state: State) -> dict:
    return {"value": state["value"] + 1, "attempts": state["attempts"] + 1}


def route(state: State) -> Literal["increment", "done"]:
    if state["value"] >= state["target"] or state["attempts"] >= state["max_attempts"]:
        return "done"
    return "increment"


def done(state: State) -> dict:
    return {"status": "reached" if state["value"] >= state["target"] else "budget_exhausted"}


def native(initial: dict) -> dict:
    state = initial.copy()
    while route(state) == "increment":
        state.update(increment(state))
    state.update(done(state))
    return state


def build_graph():
    builder = StateGraph(State)
    builder.add_node("increment", increment)
    builder.add_node("done", done)
    # Check before the first iteration too: zero budget means zero work.
    builder.add_conditional_edges(START, route)
    builder.add_conditional_edges("increment", route)
    builder.add_edge("done", END)
    return builder.compile()


def main():
    for target in [3, 20]:
        initial = {"value": 0, "target": target, "attempts": 0, "max_attempts": 4}
        result = build_graph().invoke(initial, {"recursion_limit": 20})
        print("Target:", target, "Value:", result["value"],
              "Attempts:", result["attempts"], "Status:", result["status"])
        assert result == native(initial)


if __name__ == "__main__":
    main()
