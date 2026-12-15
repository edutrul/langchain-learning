"""Prepare a safe public response while retaining candidate diagnostics."""
from support_app.services.retrieval import ABSTAIN
from support_app.workflow.state import SupportState

def mark_abstention(state: SupportState) -> dict:
    """Small routing adapter: retain the rejected candidate for inspection."""
    return {"decision": "abstained"}

def finalize(state: SupportState) -> dict:
    supported = state["validation"]["supported"]
    candidate = state["candidate"]
    answer = candidate["answer"] if supported else ABSTAIN
    citations = candidate["citations"] if supported else []
    response = {
        "answer": answer, "citations": citations,
        "source_ids": sorted({citation["source_id"] for citation in citations}),
        "retrieved_ids": state["retrieved_ids"], "tool": state["tool"],
        "status": "abstained" if answer == ABSTAIN else "answered",
        "validation": state["validation"],
        "candidate": candidate, "evidence": state["evidence"],
    }
    return {"decision": state.get("decision", "accepted"), "response": response}
