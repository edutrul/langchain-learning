"""Convert an expected tool failure into a ToolMessage the agent can inspect.

The model is scripted to make the failure reproducible. No inference is used.
"""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call, ModelCallLimitMiddleware
from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, ToolMessage


class ScriptedModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        # Test fixture only: ignores schemas and replays predefined responses.
        return self


@tool
def divide(a: int, b: int) -> float:
    """Divide a by b. The divisor must be nonzero."""
    if b == 0:
        raise ValueError("Divisor must be nonzero.")
    return a / b


@wrap_tool_call
def handle_tool_error(request, handler):
    try:
        return handler(request)
    except ValueError:
        # Keep a matching call ID; do not expose internal exception details.
        return ToolMessage(content="Cannot divide by zero. Choose a nonzero divisor.",
                           tool_call_id=request.tool_call["id"], status="error")


def build_agent():
    model = ScriptedModel(responses=[
        AIMessage(content="", tool_calls=[
            {"name": "divide", "args": {"a": 10, "b": 0}, "id": "bad1", "type": "tool_call"},
        ]),
        AIMessage(content="The divisor is zero; please provide a nonzero divisor."),
    ])
    return create_agent(model=model, tools=[divide], middleware=[
        handle_tool_error, ModelCallLimitMiddleware(run_limit=3, exit_behavior="error"),
    ])


def main():
    print("SCRIPTED MODEL: deliberately requests division by zero.")
    state = build_agent().invoke({"messages": [{"role": "user", "content": "Divide 10 by 0."}]})
    for message in state["messages"]:
        print(message.type, getattr(message, "status", ""), message.content)


if __name__ == "__main__":
    main()
