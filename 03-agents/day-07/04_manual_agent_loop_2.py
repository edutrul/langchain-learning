
"""
Manual agent loop with multiple dependent tool calls.

Turn 1: Add 17 + 25 = 42
Turn 2: Multiply 42 * 3 = 126
Turn 3: Divide 126 / 2 = 63
Turn 4: Generate final answer

Default: Real Ollama model.
--demo: Scripted responses without LLM inference.
"""

import argparse
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_ollama import ChatOllama


# ==========================================
# 1. TOOL DEFINITIONS
# ==========================================

@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers exactly."""
    return a * b


@tool
def divide(a: int, b: int) -> float:
    """Divide two integers."""
    return a / b


# ==========================================
# 2. MANUAL AGENT LOOP
# ==========================================

def run_loop(model, messages, max_turns=4):

    registry = {
        "add": add,
        "multiply": multiply,
        "divide": divide,
    }

    for turn in range(max_turns):

        print(f"\n{'=' * 50}")
        print(f"MODEL TURN {turn + 1}")
        print(f"{'=' * 50}")

        # Send the entire conversation to the LLM.
        print("Messages sent:", len(messages))

        response = model.invoke(messages)
        print("response", response)

        # Preserve the AI response.
        messages.append(response)

        print("AI content:", repr(response.content))
        print("Requested tool calls:", response.tool_calls)

        # Stop when the model requests no more tools.
        if not response.tool_calls:
            print("No more tool calls. Finishing.")
            return messages

        # Prevent excessive tool calls.
        if len(response.tool_calls) > 2:
            raise RuntimeError(
                "Too many tool calls in one response."
            )

        # Execute each requested tool.
        for call in response.tool_calls:

            tool_name = call["name"]

            print("\nRequested tool:", tool_name)
            print("Arguments:", call["args"])
            print("Call ID:", call["id"])

            if tool_name not in registry:

                reply = ToolMessage(
                    content="Tool not allowed.",
                    tool_call_id=call["id"],
                    status="error",
                )

            else:

                # Dynamically resolve the tool.
                selected_tool = registry[tool_name]

                # Execute the original Python function.
                reply = selected_tool.invoke(call)

            # Preserve the tool result.
            messages.append(reply)

            print("Tool reply:", reply.content)
            print("Reply type:", type(reply).__name__)
            print("Messages accumulated:", len(messages))

    raise RuntimeError(
        "Model-turn budget exhausted; no final answer produced."
    )


# ==========================================
# 3. MODEL CONFIGURATION
# ==========================================

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    if args.demo:

        from langchain_core.language_models.fake_chat_models import (
            FakeMessagesListChatModel,
        )

        print("SCRIPTED DEMO: No LLM inference.")

        model = FakeMessagesListChatModel(
            responses=[

                # MODEL TURN 1
                AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "add",
                            "args": {"a": 17, "b": 25},
                            "id": "call_1",
                            "type": "tool_call",
                        }
                    ],
                ),

                # MODEL TURN 2
                AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "multiply",
                            "args": {"a": 42, "b": 3},
                            "id": "call_2",
                            "type": "tool_call",
                        }
                    ],
                ),

                # MODEL TURN 3
                AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "divide",
                            "args": {"a": 126, "b": 2},
                            "id": "call_3",
                            "type": "tool_call",
                        }
                    ],
                ),

                # MODEL TURN 4
                AIMessage(
                    content="The final answer is 63."
                ),
            ]
        )

    else:

        print("REAL OLLAMA MODEL")

        model = ChatOllama(
            model=os.getenv(
                "OLLAMA_AGENT_MODEL",
                "qwen3:8b"
            ),
            temperature=0,
            reasoning=False,
            num_predict=256,
            client_kwargs={"timeout": 120},
        ).bind_tools([add, multiply, divide])

    # ==========================================
    # 4. INITIAL CONVERSATION
    # ==========================================

    messages = [
        SystemMessage(
            content=(
                "Use tools for every calculation. "
                "Request exactly one tool per turn. "
                "Wait for the tool result before requesting "
                "the next calculation. "
                "Never calculate intermediate results yourself. "
                "After all calculations are completed, "
                "provide the final answer and stop."
            )
        ),
        HumanMessage(
            content=(
                "Add 17 and 25. "
                "Multiply the result by 3. "
                "Then divide that result by 2."
            )
        ),
    ]

    # ==========================================
    # 5. START THE AGENT
    # ==========================================

    result = run_loop(model, messages)

    print("\n" + "=" * 50)
    print("COMPLETE CONVERSATION HISTORY")
    print("=" * 50)

    for index, message in enumerate(result):

        print(f"\nMessage [{index}]")
        print("Type:", type(message).__name__)
        print("Content:", repr(message.content))

        if isinstance(message, AIMessage):
            print("Tool calls:", message.tool_calls)

        if isinstance(message, ToolMessage):
            print("Tool call ID:", message.tool_call_id)

    print("\n" + "=" * 50)
    print("FINAL ANSWER:", result[-1].content)
    print("Total messages:", len(result))


if __name__ == "__main__":
    main()
