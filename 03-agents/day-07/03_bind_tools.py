"""Ask local Ollama to REQUEST a tool. This script does not execute that request."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama


@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


def main():
    # Reuse the installed tool-capable Qwen3 model; do not download a model.
    model = ChatOllama(model=os.getenv("OLLAMA_AGENT_MODEL", "qwen3:8b"),
                       temperature=0, reasoning=False, num_predict=256,
                       client_kwargs={"timeout": 120})
    bound_model = model.bind_tools([add])  # Sends schemas, not Python source.
    print("bound_model: ", bound_model)
    response = bound_model.invoke([
        SystemMessage(content="Use the add tool for addition. Do not calculate it yourself."),
        HumanMessage(content="What is 17 plus 25?"),
    ])
    print("Content:", response.content)
    print("Tool calls:", response.tool_calls)
    if not response.tool_calls:
        raise RuntimeError("The model did not request a tool. Inspect the prompt/model.")
    print("No tool was executed by this script.")


if __name__ == "__main__":
    main()
