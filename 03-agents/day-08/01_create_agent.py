"""Replace the manual loop with create_agent. Two tools, iterative execution."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain_ollama import ChatOllama


@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers exactly."""
    return a * b


def main():
    # Native orchestration fixes both the order and arguments in advance.
    total = add.invoke({"a": 2, "b": 3})
    print("Native orchestration:", multiply.invoke({"a": total, "b": 4}))
    model = ChatOllama(model=os.getenv("OLLAMA_AGENT_MODEL", "qwen3:8b"),
                       temperature=0, reasoning=False, num_predict=256,
                       client_kwargs={"timeout": 120})
    agent = create_agent(
        model=model,
        tools=[add, multiply],
        system_prompt="Use tools for every calculation. Use each result for the next step. "
                      "When you have the final result, answer briefly and stop.",
        middleware=[ModelCallLimitMiddleware(run_limit=5, exit_behavior="error")],
    )
    print("type(agent)", type(agent))
    # The model now chooses the tool names and arguments at runtime.
    state = agent.invoke({"messages": [
        {"role": "user", "content": "Add 2 and 3, then multiply the result by 4."},
    ]}, config={"recursion_limit": 20})
    for message in state["messages"]:
        print(message.type, "calls:", getattr(message, "tool_calls", []), "content:", message.content)
    if not any(isinstance(message, ToolMessage) for message in state["messages"]):
        raise RuntimeError("No tool was executed. Inspect the model's behavior.")


if __name__ == "__main__":
    main()
