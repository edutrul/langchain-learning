"""Select exactly one branch using a plain Python routing function."""

import os
from typing import Literal, TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    question: str
    answer: str


def route(state: State) -> Literal["answer", "clarify"]:
    return "answer" if "export" in state["question"].casefold() else "clarify"


def answer(state: State) -> dict:
    return {"answer": "Synthetic Alpha help: choose Export, then CSV."}


def clarify(state: State) -> dict:
    return {"answer": "Please ask about exporting Alpha data."}


def native(question: str) -> dict:
    state = {"question": question}
    state.update(answer(state) if route(state) == "answer" else clarify(state))
    return state


def build_graph():
    builder = StateGraph(State)
    builder.add_node("answer", answer)
    builder.add_node("clarify", clarify)
    builder.add_conditional_edges(START, route)
    builder.add_edge("answer", END)
    builder.add_edge("clarify", END)
    return builder.compile()


def main():
    graph = build_graph()
    for question in ["How do I EXPORT?", "What is the price?"]:
        result = graph.invoke({"question": question})
        print("Question:", question)
        print("Route:", route({"question": question}))
        print("Answer:", result["answer"])
        assert result == native(question)

    print(graph.get_graph().draw_mermaid())

if __name__ == "__main__":
    main()
