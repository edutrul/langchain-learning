"""A scripted model loops forever unless the application enforces a budget."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage


class LoopingModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


@tool
def ping() -> str:
    """Return a local diagnostic response."""
    return "pong"


def build_agent(limit_kind):
    # A one-response fake cycles forever. This tests enforcement, not reasoning.
    model = LoopingModel(responses=[
        AIMessage(
            content="",
            tool_calls=[
                {"name": "ping", "args": {}, "id": "ping1", "type": "tool_call"}
            ]),
    ])
    limiter = (ModelCallLimitMiddleware(run_limit=2, exit_behavior="error")
               if limit_kind == "model" else
               ToolCallLimitMiddleware(run_limit=2, exit_behavior="error"))
    return create_agent(model=model, tools=[ping], middleware=[limiter])


def main():
    for kind in ["model", "tool"]:
        try:
            build_agent(kind).invoke({"messages": [{"role": "user", "content": "Ping forever."}]},
                                     config={"recursion_limit": 20})
        except Exception as error:
            # Show the exact exception type without treating all failures as success.
            expected = {"model": "ModelCallLimitExceededError", "tool": "ToolCallLimitExceededError"}
            if type(error).__name__ != expected[kind]:
                raise
            print(kind, "budget stopped the loop:", type(error).__name__)


if __name__ == "__main__":
    main()
