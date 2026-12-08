"""Expose the model -> tool -> model graph with deterministic model fixtures.

Reuse Day 7's tool-call mechanics; no Ollama, paid API or cloud is needed.
The scripted model requests a tool; it does not demonstrate LLM reasoning.
"""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


def build_graph(model=None):
    if model is None:
        model = FakeMessagesListChatModel(responses=[
            AIMessage(content="", tool_calls=[
                {"name": "add", "args": {"a": 7, "b": 8}, "id": "sum1", "type": "tool_call"},
            ]),
            AIMessage(content="7 + 8 = 15."),
        ])

    def call_model(state: MessagesState) -> dict:
        return {"messages": [model.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("model", call_model)
    builder.add_node("tools", ToolNode([add]))
    builder.add_edge(START, "model")
    builder.add_conditional_edges("model", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "model")
    return builder.compile()


def main():
    print("Question: What is 7 plus 8? (scripted model)")
    result = build_graph().invoke({"messages": [HumanMessage(content="What is 7 plus 8?")]},
                                  {"recursion_limit": 10})
    for message in result["messages"]:
        print(message.type, message.content, getattr(message, "tool_calls", ""))
    assert result["messages"][2].content == "15"


if __name__ == "__main__":
    main()
