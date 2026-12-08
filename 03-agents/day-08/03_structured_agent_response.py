"""An agent uses a tool, then returns a validated final response."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field


class Calculation(BaseModel):
    total: int = Field(description="The exact result returned by add")
    explanation: str = Field(min_length=1, description="A short explanation of the calculation")


@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


def main():
    agent = create_agent(
        model=ChatOllama(model=os.getenv("OLLAMA_AGENT_MODEL", "qwen3:8b"),
                         temperature=0, reasoning=False, num_predict=256,
                         client_kwargs={"timeout": 120}),
        tools=[add],
        # This is the AGENT's final-response contract, not with_structured_output.
        # ToolStrategy uses a schema-shaped tool call to deliver that response.
        response_format=ToolStrategy(Calculation),
        middleware=[ModelCallLimitMiddleware(run_limit=5, exit_behavior="error")],
        system_prompt="First call add to compute the sum. After the result, return "
                      "the Calculation structured response. Do not call add again.",
    )
    state = agent.invoke({"messages": [{"role": "user", "content": "What is 12 plus 8?"}]})
    print("state", state)
    answer = state["structured_response"]  # Calculation instance, not an AIMessage.
    print("Type:", type(answer).__name__)
    print("Total:", answer.total)
    print("Explanation:", answer.explanation)
    print(type(state["structured_response"]))

if __name__ == "__main__":
    main()
