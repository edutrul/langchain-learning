"""Accumulate messages per thread and inspect checkpoints in RAM."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph


def reply(state: MessagesState) -> dict:
    count = sum(isinstance(message, HumanMessage) for message in state["messages"])
    return {"messages": [AIMessage(content=f"Human turns in this thread: {count}")]}


def build_graph():
    builder = StateGraph(MessagesState)
    builder.add_node("reply", reply)
    builder.add_edge(START, "reply")
    builder.add_edge("reply", END)
    return builder.compile(checkpointer=InMemorySaver())


def main():
    graph = build_graph()
    for thread, text in [("alpha", "Hello"), ("alpha", "Again"), ("beta", "Hello")]:
        config = {"configurable": {"thread_id": thread}}
        print("thread:", thread)
        print("text:", text)
        result = graph.invoke({"messages": [HumanMessage(content=text)]}, config)
        print("Thread:", thread, "Reply:", result["messages"][-1].content)
    config = {"configurable": {"thread_id": "alpha"}}
    snapshot = graph.get_state(config)
    print(type(snapshot))
    print("Snapshot:", snapshot)
    print("Alpha message count:", len(snapshot.values["messages"]))
    print(snapshot.values["messages"])
    print("Pending nodes:", snapshot.next)
    print("Has checkpoint ID:", bool(snapshot.config["configurable"]["checkpoint_id"]))
    print("History snapshots:", len(list(graph.get_state_history(config))))
    for checkpoint in graph.get_state_history(config):
        print("Step:", checkpoint.metadata["step"])
        print("Values:", checkpoint.values)
        print("Next:", checkpoint.next)
        print()


if __name__ == "__main__":
    main()
