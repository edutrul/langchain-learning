"""Inspect, then explicitly resume a simulated action with approve or reject."""

import argparse
import os
from typing import Literal, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    title: str
    status: str


def build_graph(writes: list[str], visits: list[str]):
    def review(state: State) -> Command[Literal["write", "reject"]]:
        # Diagnostic only: code before interrupt executes again on resume.
        visits.append("review entered")
        decision = interrupt({"action": "create_demo_ticket", "title": state["title"],
                              "allowed": ["approve", "reject"]})
        if decision not in ("approve", "reject"):
            raise ValueError("Decision must be approve or reject")
        return Command(goto="write" if decision == "approve" else "reject")

    def write(state: State) -> dict:
        writes.append(state["title"])  # Simulated effect, after approval only.
        return {"status": "created"}

    def reject(state: State) -> dict:
        return {"status": "rejected"}

    builder = StateGraph(State)
    for name, node in [("review", review), ("write", write), ("reject", reject)]:
        builder.add_node(name, node)
    builder.add_edge(START, "review")
    builder.add_edge("write", END)
    builder.add_edge("reject", END)
    return builder.compile(checkpointer=InMemorySaver())


def main():
    parser = argparse.ArgumentParser()
    # e.g: /Users/edutrul/Projects/langchain-learning/.venv/bin/python /Users/edutrul/Projects/langchain-learning/04-langgraph/day-12/03_interrupt_and_resume.py  --decision=approve
    parser.add_argument("--decision", choices=["approve", "reject"], default="reject")
    args = parser.parse_args()
    writes, visits = [], []
    graph = build_graph(writes, visits)
    config = {"configurable": {"thread_id": "review-demo"}}
    paused = graph.invoke({"title": "Synthetic CSV issue"}, config)
    print("Pending review:", paused["__interrupt__"][0].value)
    print("Pending nodes:", graph.get_state(config).next)
    print("Writes before decision:", writes)
    assert writes == []
    result = graph.invoke(Command(resume=args.decision), config)
    print("Decision:", args.decision, "Status:", result["status"])
    print("Writes after decision:", writes)
    print("Review entries (node restarts):", len(visits))
    assert len(writes) == (1 if args.decision == "approve" else 0)


if __name__ == "__main__":
    main()
