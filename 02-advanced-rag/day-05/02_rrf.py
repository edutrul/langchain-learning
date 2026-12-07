"""Fuse ranked Document lists with native Python, then wrap the function in LCEL."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda


def reciprocal_rank_fusion(
    rankings: dict[str, list[Document]], c: int = 60
) -> list[Document]:
    """Each distinct ID contributes at most once per branch; ranks start at 1."""
    if c < 0:
        raise ValueError("c must be non-negative")
    scores: dict[str, float] = {}
    originals: dict[str, Document] = {}
    for matches in rankings.values():
        seen: set[str] = set()
        for rank, document in enumerate(matches, start=1):
            if not document.id:
                raise ValueError("RRF requires a stable document ID")
            if document.id in seen:
                continue
            seen.add(document.id)
            originals.setdefault(document.id, document)
            scores[document.id] = scores.get(document.id, 0.0) + 1 / (c + rank)
    # ID provides a reproducible tie-break, independent of branch completion order.
    ordered_ids = sorted(scores, key=lambda document_id: (-scores[document_id], document_id))
    return [
        # Copy instead of attaching a branch-dependent score to shared Documents.
        originals[document_id].model_copy(
            update={"metadata": {**originals[document_id].metadata, "rrf_score": scores[document_id]}}
        )
        for document_id in ordered_ids
    ]


def main() -> None:
    exports = Document(id="exports", page_content="Download CSV reports.")
    imports = Document(id="imports", page_content="Inspect CSV upload errors.")
    retention = Document(id="retention", page_content="Reports expire after seven days.")
    rankings = {"lexical": [imports, exports], "semantic": [exports, retention]}
    native = reciprocal_rank_fusion(rankings)
    pipeline = RunnableLambda(reciprocal_rank_fusion)
    fused = pipeline.invoke(rankings)
    print("Native IDs:", [document.id for document in native])
    for document in fused:
        print(document.id, f"{document.metadata['rrf_score']:.6f}")
    print("Original metadata unchanged:", exports.metadata == {})


if __name__ == "__main__":
    main()

# Observed output: exports 0.032522; imports 0.016393; retention 0.016129.
# Original metadata unchanged: True. Exercise and assessment: this day's README.
