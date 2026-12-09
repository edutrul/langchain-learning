"""Inspect a graph agent and failed tool with an explicit local callback."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tracers.run_collector import RunCollectorCallbackHandler
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langsmith import tracing_context


@tool
def lookup(product: str) -> str:
    """Read the synthetic Alpha export guide."""
    if product != "alpha":
        raise ValueError("Unsupported product")
    return "Choose Export, then CSV."


def walk(run):
    yield run
    for child in run.child_runs:
        yield from walk(child)


def run_demo(product="alpha"):
    model = FakeMessagesListChatModel(responses=[
        AIMessage(content="", tool_calls=[
            {"name": "lookup", "args": {"product": product}, "id": "help1", "type": "tool_call"},
        ]),
        AIMessage(content="The tool result was received."),
    ])

    def call_model(state: MessagesState) -> dict:
        return {"messages": [model.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("model", call_model)
    builder.add_node("tools", ToolNode([lookup], handle_tool_errors=True))
    builder.add_edge(START, "model")
    builder.add_conditional_edges("model", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "model")
    graph = builder.compile()
    collector = RunCollectorCallbackHandler()
    # Local collector receives callback events; hosted LangChain tracing stays off.
    with tracing_context(enabled=False):
        result = graph.invoke({"messages": [HumanMessage(content="Show export help")]},
                              {"callbacks": [collector], "run_name": "inspect-support-agent",
                               "tags": ["day-13"], "metadata": {"fixture_version": "v1"},
                               "recursion_limit": 10})
    return result, collector.traced_runs[0]


def main():
    for product in ["alpha", "unknown"]:
        result, root = run_demo(product)
        print("Product:", product)
        for run in walk(root):
            if run.run_type in ("tool", "llm"):
                print("Run:", run.name, "type:", run.run_type, "failed:", bool(run.error))
        tool_reply = result["messages"][2]
        print("Tool status:", tool_reply.status, "call ID:", tool_reply.tool_call_id)
        print("Root failed:", bool(root.error))


if __name__ == "__main__":
    main()
