"""Day 14 scoring contracts, adapted into this independent application package."""
from langsmith.evaluation import run_evaluator
from support_app.services.retrieval import ABSTAIN, DOCUMENTS

@run_evaluator
def exact_answer(run, example):
    actual = (run.outputs or {}).get("answer")
    expected = (example.outputs or {}).get("answer")
    return {"key": "exact_answer", "score": int(isinstance(actual, str) and actual == expected)}

def score_evidence(prediction, reference, product):
    expected = set(reference["source_ids"])
    retrieved = set(prediction.get("retrieved_ids", []))
    citations = prediction.get("citations", [])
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
        recall = None
        citation_accuracy = None if not citations else 0.0
        grounded = prediction.get("answer") == ABSTAIN and not citations
    return {
        "retrieval_recall": recall, "citation_accuracy": citation_accuracy,
        "extractive_groundedness": int(grounded),
        "source_set_match": int(set(prediction.get("source_ids", [])) == expected),
        "tool_selection": int(prediction.get("tool") == reference["tool"]),
    }

@run_evaluator
def evidence_scores(run, example):
    scores = score_evidence(run.outputs or {}, example.outputs, example.inputs["product"])
    # SDK feedback scores cannot use None; absence is explicitly N/A in our report.
    return {"results": [{"key": key, "score": value}
                        for key, value in scores.items() if value is not None]}

def make_judge_evaluator(model):
    from support_app.services.generation import Candidate
    from support_app.services.judge import judge_with_ollama, validate

    @run_evaluator
    def model_support(run, example):
        outputs = run.outputs
        candidate = Candidate(answer=outputs["answer"], citations=outputs["citations"])
        evidence = outputs["evidence"]
        verdict = (judge_with_ollama(candidate, evidence, model) if evidence else
                   validate(candidate, evidence, example.inputs["product"]))
        return {"key": "ollama_support", "score": int(verdict.supported),
                "comment": verdict.reason}
    return model_support
