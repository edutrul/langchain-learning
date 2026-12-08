"""Inspect a tool request and its reply. The request is a fixture, not an LLM decision."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from langchain_core.messages import AIMessage, ToolMessage


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


def main():
    # A real tool-capable LLM can generate this same normalized message shape.
    request = AIMessage(content="", tool_calls=[
        {
            "name": "add",
            "args":
                {
                    "a": 2,
                    "b": 3
                },
            "id": "call_add_1",
            "type": "tool_call"
        },
    ])
    print("Requested calls:", request.tool_calls)
    call = request.tool_calls[0]
    print("Call:", call)
    # Supplying the entire tool call makes .invoke return a ToolMessage.
    reply = add.invoke(call)
    assert isinstance(reply, ToolMessage)
    print("Reply as object:", reply)
    print("reply.content:", reply.content)
    print("Matching IDs:", reply.tool_call_id == call["id"])
    # Supplying ONLY arguments returns the function's result instead.
    print("Arguments-only result:", add.invoke(call["args"]))
    print(type(add.invoke(call["args"])))
    print(type(add.invoke(call)))

if __name__ == "__main__":
    main()
