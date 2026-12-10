"""Cross-thread application memory via Store and trusted runtime context."""

from dataclasses import dataclass
import os
from typing import TypedDict

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore


@dataclass
class UserContext:
    user_id: str


class State(TypedDict):
    question: str
    answer: str


def answer(state: State, runtime: Runtime[UserContext]) -> dict:
    # Application-owned namespace scopes data to this user, independently of thread.
    namespace = ("preferences", runtime.context.user_id)
    item = runtime.store.get(namespace, "style")
    print("item:", item)
    style = item.value["style"] if item else "default"
    return {"answer": f"Style={style}; question={state['question']}"}


def build_graph(store):
    builder = StateGraph(State, context_schema=UserContext)
    builder.add_node("answer", answer)
    builder.add_edge(START, "answer")
    builder.add_edge("answer", END)
    return builder.compile(checkpointer=InMemorySaver(), store=store)


def main():
    store = InMemoryStore()
    store.put(("preferences", "learner"), "style", {"style": "concise"})
    graph = build_graph(store)
    for thread, user in [("one", "learner"), ("two", "learner"), ("three", "other")]:
        result = graph.invoke({"question": "Explain nodes"},
                              {"configurable": {"thread_id": thread}},
                              context=UserContext(user_id=user))
        print("Thread:", thread, "User:", user, result["answer"])


if __name__ == "__main__":
    main()
