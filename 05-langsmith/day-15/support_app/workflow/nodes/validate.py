"""Reject unsupported output before it reaches the user."""
from langgraph.runtime import Runtime
from support_app.config import Settings
from support_app.services.generation import Candidate
from support_app.services.judge import validate, judge_with_ollama
from support_app.workflow.state import SupportState

def validate_node(state: SupportState, runtime: Runtime[Settings]) -> dict:
    candidate = Candidate.model_validate(state["candidate"])
    verdict = validate(candidate, state["evidence"], state["product"])
    if runtime.context.judge == "ollama" and verdict.supported and state["evidence"]:
        model_verdict = judge_with_ollama(candidate, state["evidence"], runtime.context.model)
        verdict = model_verdict.model_copy(update={
            "metadata": {"validator": "deterministic+ollama",
                         "deterministic_supported": True}})
    return {"validation": verdict.model_dump()}

def route_validation(state: SupportState) -> str:
    return "accept" if state["validation"]["supported"] else "reject"
