"""When to use add_conditional_edges versus Command.

Use add_conditional_edges when the router only needs to choose the next node
from existing state. Example: an earlier node has already saved category="large";
the router reads that category and returns "large" to select extra review.
The earlier node can update state normally; the routing function stays separate.

Use Command when the SAME node should calculate a value, save it in shared
state, and choose the next node. In this script, classify receives amount=100,
calculates category="large", and returns:
    Command(update={"category": "large"}, goto="large")
The large node then reads the updated category and produces "large: extra review".

Both designs can implement the same workflow. Command keeps the state update
and routing decision together instead of splitting them across a node and router.
Conditional edges are not limited to one destination: they can also fan out to
multiple nodes. The distinction here is routing alone versus update + routing.
"""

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
    # Apply the category update before the selected node reads shared state.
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
    graph = build_graph()
    # Framework-level safety limit, measured in graph supersteps.
    config = {"recursion_limit": 20}
    for amount in [20, 100]:
        initial = {"amount": amount}
        result = graph.invoke(initial, config)
        print("Amount:", amount, "Answer:", result["answer"])

        # Complete accumulated state.
        print("\nGraph -- using stream_mode='values':")
        for state in graph.stream(initial, config, stream_mode="values"):
            print("State:", state)

        # Individual node updates.
        print("\nGraph -- using stream_mode='updates':")
        for update in graph.stream(initial, config, stream_mode="updates"):
            print("Update:", update)
        print()

if __name__ == "__main__":
    main()
