"""See node updates separately from accumulated state; no token streaming."""

import os
from typing import TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str
    count: int


def clean(state: State) -> dict:
    return {"text": state["text"].strip()}


def count(state: State) -> dict:
    return {"count": len(state["text"].split())}


def build_graph():
    builder = StateGraph(State)
    builder.add_node("clean", clean)
    builder.add_node("count", count)
    builder.add_edge(START, "clean")
    builder.add_edge("clean", "count")
    builder.add_edge("count", END)
    return builder.compile()


def main():
    graph = build_graph()
    initial = {"text": "  graph state updates  "}
    print("Input:", initial)
    # "updates" = Partial update.
    # "values" = Complete state snapshot.
    for update in graph.stream(initial, stream_mode="updates"):
        print("Update:", update)
    # This starts another independent run; stream already executed the first.
    print("Final (separate run):", graph.invoke(initial))


if __name__ == "__main__":
    main()
