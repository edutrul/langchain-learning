"""Test model and tool execution limits with live logging."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
    before_model,
)
from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage

model_count = 0
tool_count = 0


class LoopingModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


@before_model
def inspect_model(state, runtime):
    global model_count
    model_count += 1
    print(f"Model call #{model_count}", flush=True)


@tool
def ping() -> str:
    """Return a local diagnostic response."""
    global tool_count
    tool_count += 1
    print(f"Tool execution #{tool_count}: pong", flush=True)
    return "pong"


def build_agent(limit_kind):
    model = LoopingModel(responses=[
        AIMessage(content="", tool_calls=[
            {
                "name": "ping",
                "args": {},
                "id": f"ping{i}",
                "type": "tool_call"
            }
        ])
        for i in range(1, 10)
    ])

    limiter = (
        ModelCallLimitMiddleware(run_limit=2, exit_behavior="error")
        if limit_kind == "model"
        else ToolCallLimitMiddleware(run_limit=2, exit_behavior="error")
    )

    return create_agent(
        model=model,
        tools=[ping],
        middleware=[limiter, inspect_model]
    )


def main():
    global model_count, tool_count

    for kind in ["model", "tool"]:
        model_count = 0
        tool_count = 0

        print(f"\n--- Testing {kind} limiter ---")

        try:
            agent = build_agent(kind)

            # print(agent.get_graph().draw_ascii())

            agent.invoke(
                {"messages": [
                    {"role": "user", "content": "Ping forever."}
                ]},
                config={"recursion_limit": 100}
            )

        except Exception as error:
            expected = {
                "model": "ModelCallLimitExceededError",
                "tool": "ToolCallLimitExceededError"
            }

            if type(error).__name__ != expected[kind]:
                raise

            print("STOPPED:", type(error).__name__)

        print(f"Total model calls: {model_count}")
        print(f"Total tool executions: {tool_count}")


if __name__ == "__main__":
    main()