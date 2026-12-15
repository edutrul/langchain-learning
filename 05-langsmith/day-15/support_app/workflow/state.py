"""Serializable state shared by four primary graph nodes."""
from typing import TypedDict

class SupportState(TypedDict, total=False):
    question: str
    product: str
    evidence: list[dict]
    retrieved_ids: list[str]
    tool: str
    candidate: dict
    validation: dict
    decision: str
    response: dict
