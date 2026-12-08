"""Return a state update and next-node selection together with Command."""

import os
from typing import Literal, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class State(TypedDict):
    amount: int
    category: str
    answer: str


def classify(state: State) -> Command[Literal["small", "large"]]:
    destination = "large" if state["amount"] >= 100 else "small"
    return Command(update={"category": destination}, goto=destination)


def small(state: State) -> dict:
    return {"answer": f"{state['category']}: routine review"}


def large(state: State) -> dict:
    return {"answer": f"{state['category']}: extra review"}


def build_graph():
    builder = StateGraph(State)
    for name, node in [("classify", classify), ("small", small), ("large", large)]:
        builder.add_node(name, node)
    builder.add_edge(START, "classify")
    # No static outgoing edge from classify: Command selects the destination.
    builder.add_edge("small", END)
    builder.add_edge("large", END)
    return builder.compile()


def main():
    for amount in [20, 100]:
        result = build_graph().invoke({"amount": amount})
        print("Amount:", amount, "Answer:", result["answer"])


if __name__ == "__main__":
    main()
