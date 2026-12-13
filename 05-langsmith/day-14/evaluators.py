"""Explicit narrow scoring rules for the synthetic support contract."""

from langsmith.evaluation import run_evaluator
from langsmith.schemas import Example, Run

from lab_data import ABSTAIN, DOCUMENTS


@run_evaluator
def exact_answer(run: Run, example: Example) -> dict:
    """Compare the actual answer against the reference answer.
    Run: represents the actual application execution.
    Example: represents the reference test case (ground truth).
    Returns a binary score:
        1 = exact match
        0 = mismatch
    """
    actual = (run.outputs or {}).get("answer")
    expected = (example.outputs or {}).get("answer")
    return {
        "key": "exact_answer",
        "score": int(
            isinstance(actual, str) and actual == expected
        )
    }

def score_evidence(prediction: dict, reference: dict, product: str) -> dict:
    expected = set(reference["source_ids"])
    retrieved = set(prediction.get("retrieved_ids", []))
    citations = prediction.get("citations", [])
    # Validate every claim/citation in this deliberately extractive fixture.
    valid = []
    for citation in citations:
        source_id = citation.get("source_id")
        quote = citation.get("quote", "")
        document = DOCUMENTS.get(source_id)
        valid.append(bool(document and source_id in retrieved and quote
                          and document["product"] == product and quote in document["text"]
                          and prediction.get("answer") == quote))
    if expected:
        recall = len(expected & retrieved) / len(expected)
        citation_accuracy = sum(valid) / len(valid) if valid else 0.0
        grounded = bool(citations) and all(valid)
    else:
        # A no-evidence case is a separate abstention task, not recall=1.
        recall = None
        citation_accuracy = None if not citations else 0.0
        grounded = prediction.get("answer") == ABSTAIN and not citations
    return {"retrieval_recall": recall, "citation_accuracy": citation_accuracy,
            "extractive_groundedness": int(grounded),
            "source_set_match": int(set(prediction.get("source_ids", [])) == expected),
            "tool_selection": int(prediction.get("tool") == reference["tool"])}
