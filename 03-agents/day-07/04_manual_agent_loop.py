"""A bounded tool-execution loop, written before using create_agent.

Default: real local Ollama. --demo: explicitly scripted messages, no inference.
"""

import argparse
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_ollama import ChatOllama


@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


def run_loop(model, messages, max_turns=4):
    registry = {"add": add}  # Explicit allowlist; never eval() a model's tool name.
    for turn in range(max_turns):
        print("model", model)
        response = model.invoke(messages)
        messages.append(response)  # Preserve the model's tool requests.
        print("Model turn:", turn + 1, "calls:", response.tool_calls)
        if not response.tool_calls:
            return messages
        if len(response.tool_calls) > 2:
            raise RuntimeError("Too many tool calls in one response.")
        for call in response.tool_calls:
            if call["name"] not in registry:
                reply = ToolMessage(content="Tool not allowed.", tool_call_id=call["id"], status="error")
            else:
                print("Call:", call)
                # Python executes the tool; the LLM only requested it.
                reply = registry[call["name"]].invoke(call)
                print("reply:", reply)
            messages.append(reply)
            print("Tool reply:", reply.content)
    raise RuntimeError("Model-turn budget exhausted; no final answer produced.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo:
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel

        print("SCRIPTED DEMO: tool requests and final text are predefined.")
        model = FakeMessagesListChatModel(responses=[
            AIMessage(content="", tool_calls=[
                {"name": "add", "args": {"a": 17, "b": 25}, "id": "sum1", "type": "tool_call"},
            ]),
            AIMessage(content="17 plus 25 is 42."),
        ])
    else:
        model = ChatOllama(model=os.getenv("OLLAMA_AGENT_MODEL", "qwen3:8b"),
                           temperature=0, reasoning=False, num_predict=256,
                           client_kwargs={"timeout": 120}).bind_tools([add])
    messages = [
        SystemMessage(content="Use add for addition. After receiving the result, answer and stop."),
        HumanMessage(content="What is 17 plus 25?"),
    ]
    result = run_loop(model, messages)
    print("Final:", result[-1].content)


if __name__ == "__main__":
    main()
