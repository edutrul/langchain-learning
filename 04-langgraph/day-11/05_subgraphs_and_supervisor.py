"""A deterministic supervisor delegates to a subgraph with a private schema.

This is a routing architecture fixture, not autonomous LLM delegation.
"""

import os
from typing import Literal, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class ParentState(TypedDict):
    question: str
    answer: str


class SpecialistState(TypedDict):
    raw: str
    cleaned: str
    reply: str


def clean(state: SpecialistState) -> dict:
    return {"cleaned": state["raw"].strip().casefold()}


def lookup(state: SpecialistState) -> dict:
    return {"reply": f"Alpha export guide for: {state['cleaned']}"}


def build_specialist():
    builder = StateGraph(SpecialistState)
    builder.add_node("clean", clean)
    builder.add_node("lookup", lookup)
    builder.add_edge(START, "clean")
    builder.add_edge("clean", "lookup")
    builder.add_edge("lookup", END)
    return builder.compile()


def route(state: ParentState) -> Literal["specialist", "fallback"]:
    return "specialist" if "export" in state["question"].casefold() else "fallback"


def fallback(state: ParentState) -> dict:
    return {"answer": "No specialist is registered for this topic."}


def build_graph():
    specialist = build_specialist()

    def delegate(state: ParentState) -> dict:
        # Explicit schema boundary: only raw goes in, only reply comes out.
        result = specialist.invoke({"raw": state["question"]})
        return {"answer": result["reply"]}

    builder = StateGraph(ParentState)
    builder.add_node("specialist", delegate)
    builder.add_node("fallback", fallback)
    builder.add_conditional_edges(START, route)
    builder.add_edge("specialist", END)
    builder.add_edge("fallback", END)
    return builder.compile()


def main():
    for question in ["  EXPORT Alpha  ", "Billing?"]:
        result = build_graph().invoke({"question": question})
        print("Question:", repr(question))
        print("Parent output:", result)
        assert "cleaned" not in result


if __name__ == "__main__":
    main()
