"""Pause before a simulated write; approve or reject explicitly.

No real ticket system is connected. Only an in-memory list can change.
Default decision is reject. Use --decision approve to exercise that path.
This briefly uses a checkpointer; deeper persistence belongs to Day 12.
"""

import argparse
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, ModelCallLimitMiddleware, human_in_the_loop
from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command


class ScriptedModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def build_agent(writes):
    @tool
    def create_ticket(title: str) -> str:
        """Create a simulated support ticket in memory."""
        writes.append(title)
        return "Simulated ticket created."

    model = ScriptedModel(responses=[
        AIMessage(content="", tool_calls=[
            {"name": "create_ticket", "args": {"title": "CSV export issue"},
             "id": "ticket1", "type": "tool_call"},
        ]),
        # Neutral wording works for either decision; this is not model reasoning.
        AIMessage(content="The approval decision has been processed."),
    ])
    human_in_the_loop = HumanInTheLoopMiddleware(
        interrupt_on={
            "create_ticket": {
                "allowed_decisions": ["approve", "reject"]
            }
        }
    )
    return create_agent(
        model=model, tools=[create_ticket], checkpointer=InMemorySaver(),
        middleware=[human_in_the_loop, ModelCallLimitMiddleware(run_limit=4, exit_behavior="error")],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--decision", choices=["approve", "reject"], default="reject")
    args = parser.parse_args()
    writes = []
    agent = build_agent(writes)
    config = {"configurable": {"thread_id": "approval-demo"}}
    # Start execution.
    paused = agent.invoke({"messages": [{"role": "user", "content": "Create a support ticket."}]}, config)
    print("paused", paused)
    pending = paused["__interrupt__"][0].value
    print("Pending type:", type(pending))
    print("Pending keys:", pending.keys())
    print("Action requests:", pending["action_requests"])
    print("Action requests type:", type(pending["action_requests"]))
    print("Pending review_configs:", pending["review_configs"])

    print("Writes before decision:", writes)
    assert writes == []
    decision = {"type": args.decision}
    if args.decision == "reject":
        decision["message"] = "Do not create this ticket."
    # Resume execution.
    result = agent.invoke(Command(resume={"decisions": [decision]}), config)
    print("Decision:", args.decision)
    print("Writes after decision:", writes)
    print("Final:", result["messages"][-1].content)
    assert len(writes) == (1 if args.decision == "approve" else 0)


if __name__ == "__main__":
    main()
