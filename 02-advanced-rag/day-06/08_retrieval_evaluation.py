"""Evaluate real lexical, semantic and fused retrieval against tiny synthetic labels."""

import os
import re

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from rank_bm25 import BM25Okapi


def retrieval_metrics(retrieved: list[str], relevant: set[str], k: int = 2) -> dict:
    """P@k uses denominator k; recall/MRR are undefined for no-answer labels."""
    if k < 1:
        raise ValueError("k must be positive")
    ranked = list(dict.fromkeys(retrieved))[:k]
    hits = len(set(ranked) & relevant)
    if not relevant:
        return {"precision": 0.0, "recall": None, "mrr": None,
                "empty_result": float(not ranked)}
    reciprocal_rank = next((1 / rank for rank, document_id in enumerate(ranked, 1)
                            if document_id in relevant), 0.0)
    return {"precision": hits / k, "recall": hits / len(relevant),
            "mrr": reciprocal_rank, "empty_result": float(not ranked)}


def main() -> None:
    documents = [
        Document(id="exports", page_content="Download CSV reports from the exports screen."),
        Document(id="retention", page_content="Exported reports expire after seven days."),
        Document(id="passwords", page_content="Reset your password using an email link."),
        Document(id="billing", page_content="Invoices appear on the billing page."),
        Document(id="imports", page_content="CSV upload errors appear in the import log."),
    ]
    tokenize = lambda text: re.findall(r"\w+", text.lower())
    index = BM25Okapi([tokenize(document.page_content) for document in documents])

    def lexical(query: str) -> list[Document]:
        scores = index.get_scores(tokenize(query))
        order = sorted(range(len(documents)), key=lambda position: scores[position], reverse=True)
        return [documents[position] for position in order if scores[position] > 0][:2]

    store = InMemoryVectorStore(OllamaEmbeddings(model="nomic-embed-text:v1.5"))
    store.add_documents(documents, ids=[document.id for document in documents])
    retrieval = RunnableParallel(lexical=RunnableLambda(lexical),
        semantic=store.as_retriever(search_kwargs={"k": 2}))

    def fused_ids(rankings: dict) -> list[str]:
        scores = {}
        for matches in rankings.values():
            seen = set()
            for rank, document in enumerate(matches, 1):
                if document.id in seen:
                    continue
                seen.add(document.id)
                scores[document.id] = scores.get(document.id, 0.0) + 1 / (60 + rank)
        return sorted(scores, key=lambda document_id: (-scores[document_id], document_id))[:2]

    cases = [
        ("CSV download", {"exports"}),
        ("When do exported reports expire?", {"retention"}),
        ("reset password email", {"passwords"}),
        ("Where are invoices?", {"billing"}),
        ("aardvark", set()),  # Intentionally unrelated query with no relevant document.
    ]
    aggregates = {name: [] for name in ["lexical", "semantic", "hybrid"]}
    for query, relevant in cases:
        rankings = retrieval.invoke(query)
        outputs = {name: [document.id for document in matches] for name, matches in rankings.items()}
        outputs["hybrid"] = fused_ids(rankings)
        print("Query:", query, "Relevant:", sorted(relevant))
        for name, ids in outputs.items():
            metrics = retrieval_metrics(ids, relevant, k=2)
            aggregates[name].append(metrics)
            print(name, ids, metrics)
    print("Summary: answerable-query averages; no-answer cases scored separately")
    for name, rows in aggregates.items():
        answerable = [row for row in rows if row["recall"] is not None]
        negative = [row for row in rows if row["recall"] is None]
        print(name, {metric: round(sum(row[metric] for row in answerable) / len(answerable), 3)
                     for metric in ["precision", "recall", "mrr"]},
              "no-answer empty-result rate:", sum(row["empty_result"] for row in negative) / len(negative))


if __name__ == "__main__":
    main()

# Observed local answerable averages for all 3 methods: P@2=.5, Recall@2=1, MRR@2=1.
# Unrelated query: lexical [], semantic/hybrid ['exports', 'imports'].
# No-answer empty-result rates: lexical 1, semantic 0, hybrid 0.
# Tiny synthetic corpus only; semantic ordering may vary. Exercise: README.
