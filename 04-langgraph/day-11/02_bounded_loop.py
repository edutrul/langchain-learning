"""
Bounded loops in LangGraph.

PURPOSE:
Compare native Python loops with graph-based orchestration.

KEY CONCEPTS:
- Bounded loop: Repeat until success or budget exhaustion.
- Success condition: The desired objective is achieved.
- Work budget: Maximum number of allowed attempts.
- Conditional cycle: Route execution back to a previous node.
- Graceful termination: Finish with an explicit status.
- Recursion limit: Framework-level protection against infinite loops.
- Defense in depth: Application and framework-level safety limits.

REAL-WORLD AI EXAMPLE:
Imagine an LLM repeatedly improving an answer.

    value        = Current quality score.
    target       = Desired quality score.
    attempts     = Number of improvement attempts.
    max_attempts = Maximum allowed attempts.

Progress and effort are independent: an attempt does not
necessarily improve the quality of an answer.
"""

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
    # Simulates an improvement operation, such as an LLM call.
    return {
        "value": state["value"] + 1,
        "attempts": state["attempts"] + 1,
    }


def route(state: State) -> Literal["increment", "done"]:
    # Stop when the target is reached or the work budget is exhausted.
    if (
        state["value"] >= state["target"]
        or state["attempts"] >= state["max_attempts"]
    ):
        return "done"

    return "increment"


def done(state: State) -> dict:
    # Graceful termination: success takes priority over budget exhaustion.
    return {
        "status": "reached"
        if state["value"] >= state["target"]
        else "budget_exhausted"
    }


def native(initial: dict) -> dict:
    # Native Python orchestration using a traditional while loop.
    state = initial.copy()

    while route(state) == "increment":
        state.update(increment(state))

    state.update(done(state))
    return state


def build_graph():
    builder = StateGraph(State)

    builder.add_node("increment", increment)
    builder.add_node("done", done)

    # Check termination conditions before the first iteration.
    builder.add_conditional_edges(START, route)

    # Conditional cycle: repeat increment or route to done.
    builder.add_conditional_edges("increment", route)

    builder.add_edge("done", END)

    return builder.compile()


def main():
    graph = build_graph()

    # Framework-level safety limit, measured in graph supersteps.
    config = {"recursion_limit": 20}

    for target in [3, 20]:

        initial = {
            "value": 0,
            "target": target,
            "attempts": 0,
            "max_attempts": 4,
        }

        result = graph.invoke(initial, config)

        print(
            "Target:", target,
            "Value:", result["value"],
            "Attempts:", result["attempts"],
            "Status:", result["status"],
        )

        assert result == native(initial)

        # Complete accumulated state.
        print("\nGraph -- using stream_mode='values':")

        for state in graph.stream(initial, config, stream_mode="values"):
            print("State:", state)

        # Individual node updates.
        print("\nGraph -- using stream_mode='updates':")

        for update in graph.stream(initial, config, stream_mode="updates"):
            print("Update:", update)

        print()

    # FYI: invoke() and each stream() call are independent executions.
    # Avoid unnecessary repeated executions with expensive LLM calls.


if __name__ == "__main__":
    main()