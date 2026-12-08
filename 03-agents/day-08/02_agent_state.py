"""Agent state contains messages and application fields. No persistence yet."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import before_model, ModelCallLimitMiddleware
from langchain.tools import tool
from langchain_ollama import ChatOllama


class SupportState(AgentState):
    product: str


@before_model(state_schema=SupportState)
def inspect_state(state, runtime):
    # A hook reads the state before EACH model call.
    print("Product:", state["product"], "message count:", len(state["messages"]))
    # Returning None means no state update. Printing does not alter the prompt.
    return None


@tool
def lookup_export_help() -> str:
    """Read synthetic Alpha documentation about CSV exports."""
    return "Alpha: download CSV reports from the exports screen."


def main():
    agent = create_agent(
        model=ChatOllama(model=os.getenv("OLLAMA_AGENT_MODEL", "qwen3:8b"),
                         temperature=0, reasoning=False, num_predict=256,
                         client_kwargs={"timeout": 120}),
        tools=[lookup_export_help],
        state_schema=SupportState,
        middleware=[inspect_state, ModelCallLimitMiddleware(run_limit=4, exit_behavior="error")],
        system_prompt="Use lookup_export_help to answer the question, then stop.",
    )
    result = agent.invoke({
        "product": "Alpha",
        "messages": [{"role": "user", "content": "How can I download a CSV report?"}],
    })
    print("result", result)
    print("State keys:", sorted(result))
    print("Preserved product:", result["product"])
    print("Final message:", result["messages"][-1].content)


if __name__ == "__main__":
    main()
