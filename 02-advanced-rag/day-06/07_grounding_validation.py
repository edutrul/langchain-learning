"""Check evidence provenance and an extractive claim contract with native Python.

Known source IDs alone are insufficient. Exact evidence checks do not establish
source truth, question relevance, completeness, or entailment of paraphrases.
"""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, Field


class Claim(BaseModel):
    text: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)


def validate_grounding(request: dict) -> dict:
    """dict(claims, documents) -> dict(accepted, errors, abstain). No model call."""
    by_id = {document.id: document for document in request["documents"]}
    errors = []
    for index, claim in enumerate(request["claims"], 1):
        document = by_id.get(claim.source_id)
        if document is None:
            errors.append(f"Claim {index}: unknown source")
        elif not claim.quote.strip() or claim.quote not in document.page_content:
            errors.append(f"Claim {index}: quote absent from cited source")
        elif claim.text != claim.quote:
            errors.append(f"Claim {index}: claim is not the exact evidence quote")
    has_claims = bool(request["claims"])
    return {"accepted": has_claims and not errors, "errors": errors,
            "abstain": not has_claims or bool(errors)}


def main() -> None:
    text = "Exported reports expire after seven days."
    documents = [Document(id="retention", page_content=text, metadata={"source": "retention.txt"})]
    cases = {
        "supported": [Claim(text=text, source_id="retention", quote=text)],
        "invented source": [Claim(text=text, source_id="made-up", quote=text)],
        "invented evidence": [Claim(text="Reports never expire.", source_id="retention", quote="Reports never expire.")],
        "unsupported claim with real quote": [Claim(text="Reports never expire.", source_id="retention", quote=text)],
        "no answer": [],
    }
    validator = RunnableLambda(validate_grounding)
    for label, claims in cases.items():
        print(label, validator.invoke({"claims": claims, "documents": documents}))


if __name__ == "__main__":
    main()

# Observed: supported -> accepted True, abstain False.
# Invented source/evidence and unsupported claim -> accepted False, abstain True.
# No answer -> accepted False, errors [], abstain True. Exercise: README.
