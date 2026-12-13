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

def score_evidence(
    prediction: dict,
    reference: dict,
    product: str
) -> dict:
    """Evaluate retrieval, citations, grounding and tool selection.
    Args:
        prediction: Actual application outputs.
        reference: Expected outputs (Ground Truth).
        product: Expected product for the test case.
    Returns:
        A dictionary containing five evaluation metrics.
        Scores range from 0 to 1.
        None means a metric is not applicable.
    """
    # Expected and actually retrieved document IDs.
    expected = set(reference["source_ids"])
    retrieved = set(prediction.get("retrieved_ids", []))
    citations = prediction.get("citations", [])
    # Validate each citation against the original documents.
    valid = []
    for citation in citations:
        source_id = citation.get("source_id")
        quote = citation.get("quote", "")
        document = DOCUMENTS.get(source_id)
        # A citation is valid only if all conditions are met:
        # - The document exists and was retrieved.
        # - The quote is not empty.
        # - The document belongs to the expected product.
        # - The quote exists in the original document.
        # - The generated answer exactly matches the quote.
        valid.append(bool(
            document
            and source_id in retrieved
            and quote
            and document["product"] == product
            and quote in document["text"]
            and prediction.get("answer") == quote
        ))
    if expected:
        # RETRIEVAL RECALL:
        # Fraction of expected documents successfully retrieved.
        recall = len(expected & retrieved) / len(expected)
        # CITATION ACCURACY:
        # Fraction of citations that passed validation.
        citation_accuracy = (
            sum(valid) / len(valid) if valid else 0.0
        )
        # EXTRACTIVE GROUNDEDNESS:
        # At least one citation exists and all citations are valid.
        grounded = bool(citations) and all(valid)
    else:
        # ABSTENTION:
        # No supporting documents are expected for this case.
        # Retrieval recall is therefore not applicable.
        recall = None
        # Unexpected citations are considered invalid.
        citation_accuracy = None if not citations else 0.0
        # Verify that the application correctly abstains
        # instead of generating an unsupported answer.
        grounded = (
            prediction.get("answer") == ABSTAIN
            and not citations
        )
    return {
        "retrieval_recall": recall,
        "citation_accuracy": citation_accuracy,
        "extractive_groundedness": int(grounded),
        # SOURCE SET MATCH:
        # Verify that reported sources exactly match
        # the expected sources.
        "source_set_match": int(
            set(prediction.get("source_ids", [])) == expected
        ),
        # TOOL SELECTION:
        # Verify that the correct tool was selected.
        "tool_selection": int(
            prediction.get("tool") == reference["tool"]
        )
    }