"""Middleware builds a prompt from trusted runtime context."""

from dataclasses import dataclass
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import dynamic_prompt, ModelRequest, ModelCallLimitMiddleware
from langchain.tools import tool
from langchain_ollama import ChatOllama


@dataclass
class TutorContext:
    audience: str


@dynamic_prompt
def tutor_prompt(request: ModelRequest) -> str:

    audience = request.runtime.context.audience
    count = len(request.state["messages"])
    style = (
        "Use familiar words and explain the result."
        if audience == "beginner"
        else "Be concise."
    )
    prompt = (
        "You are a tutor. "
        "Use add for addition, then answer and stop. "
        + style +
        "\nConversation message count..: " + str(count)
    )
    print("Dynamic system prompt:", prompt)
    return prompt

@tool
def add(a: int, b: int) -> int:
    """Add two integers exactly."""
    return a + b


def main():
    model = ChatOllama(model=os.getenv("OLLAMA_AGENT_MODEL", "qwen3:8b"),
               temperature=0, reasoning=False, num_predict=256,
               client_kwargs={"timeout": 120})
    agent = create_agent(
        model=model,
        tools=[add],
        context_schema=TutorContext,
        middleware=[tutor_prompt, ModelCallLimitMiddleware(run_limit=4, exit_behavior="error")],
    )
    context = TutorContext(audience="expert")
    print("context.audience..:", context.audience)
    state = agent.invoke(
        {"messages": [{"role": "user", "content": "What is 9 plus 6?"}]},
        context=context,
    )
    print("Final:", state["messages"][-1].content)


if __name__ == "__main__":
    main()
