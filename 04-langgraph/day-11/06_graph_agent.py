"""
Build a simplified agent graph using a deterministic model.

KEY CONCEPTS:
- MessagesState: Shared message state with the add_messages reducer.
- ToolNode: Prebuilt Runnable that executes requested tools.
- tools_condition: Prebuilt conditional routing function.
- Agent loop: Model -> Tool -> Model until no tool calls remain.
- Path map: Optional mapping between routing results and node names.

This exercise demonstrates agent orchestration, not LLM reasoning.
No Ollama, paid API or cloud service is required.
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
                {
                    "name": "add",
                    "args": {"a": 7, "b": 8},
                    "id": "sum1",
                    "type": "tool_call"
                },
            ]),
            AIMessage(content="7 + 8 = 15."),
        ])

    def call_model(state: MessagesState) -> dict:
        return {"messages": [model.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)

    builder.add_node("model", call_model)

    # add_node accepts both Python callables and Runnable instances.
    # ToolNode inherits from RunnableCallable, which inherits from Runnable.
    # It executes requested tools and returns ToolMessages.
    builder.add_node("tools", ToolNode([add]))

    builder.add_edge(START, "model")

    # tools_condition returns Literal["tools", "__end__"].
    # Since these destinations match our node name and END constant,
    # an explicit path_map {"tools": "tools", END: END} is unnecessary.
    builder.add_conditional_edges("model", tools_condition)

    # Agent loop: return tool results to the model for the next response.
    builder.add_edge("tools", "model")

    return builder.compile()


def main():
    print("Question: What is 7 plus 8? (scripted model)")

    graph = build_graph()
    initial = {"messages": [HumanMessage(content="What is 7 plus 8?")]}
    config = {"recursion_limit": 10}

    result = graph.invoke(initial, config)

    for message in result["messages"]:
        print(message.type, message.content, getattr(message, "tool_calls", ""))

    assert result["messages"][2].content == "15"

    # Each stream executes the graph again; it does not replay invoke().
    # Observe the complete accumulated message state.
    print("\nGraph -- using stream_mode='values':")

    for state in graph.stream(initial, config, stream_mode="values"):
        print("State:", state)

    # Observe individual model-node and tool-node outputs.
    print("\nGraph -- using stream_mode='updates':")

    for update in graph.stream(initial, config, stream_mode="updates"):
        print("Update:", update)

    print()


if __name__ == "__main__":
    main()