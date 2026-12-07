"""Send one query to BM25 and semantic retrieval using RunnableParallel.

Run from the IDE or repository root. Requires local Ollama with the already
installed nomic-embed-text:v1.5 model. The index is rebuilt on each run.
"""

import os
import re

# Keep this lesson local even when the parent shell enables cloud tracing.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    """Apply the same simple lowercase tokenizer to corpus and query."""
    return re.findall(r"\w+", text.lower())


def main() -> None:
    documents = [
        Document(id="exports", page_content="Download CSV reports from the exports screen.",
                 metadata={"source": "exports.txt"}),
        Document(id="csv-errors", page_content="CSV import errors appear in the upload log.",
                 metadata={"source": "imports.txt"}),
        Document(id="retention", page_content="Exported reports expire after seven days.",
                 metadata={"source": "retention.txt"}),
        Document(id="passwords", page_content="Reset your password using an email link.",
                 metadata={"source": "passwords.txt"}),
        Document(id="billing", page_content="Invoices are available on the billing page.",
                 metadata={"source": "billing.txt"}),
    ]
    k = 2
    # Native BM25 builds an index from list[list[str]]; it does not embed text.
    bm25 = BM25Okapi([tokenize(document.page_content) for document in documents])

    def lexical_search(query: str) -> list[Document]:
        """Adapt BM25's score array to the Document contract used in Day 4."""
        scores = bm25.get_scores(tokenize(query))
        # sorted returns indices in descending score order; ties keep corpus order.
        ranked_indices = sorted(range(len(documents)), key=lambda index: scores[index], reverse=True)
        # Exclude zero-score documents: a lexical query can return fewer than k.
        return [documents[index] for index in ranked_indices if scores[index] > 0][:k]

    embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")
    store = InMemoryVectorStore(embeddings)
    # Both indexes use the same corpus and stable IDs, ready for later fusion.
    store.add_documents(documents, ids=[document.id for document in documents])
    semantic_retriever = store.as_retriever(search_kwargs={"k": k})
    query = "CSV download"

    # Plain Python baseline: same input, two calls, a dictionary of results.
    # These two calls run sequentially.
    native_results = {
        "lexical": lexical_search(query),
        "semantic": semantic_retriever.invoke(query),
    }

    # RunnableLambda wraps a function; pass the function without calling it.
    # The retriever already implements Runnable, so it needs no extra wrapper.
    retrieval = RunnableParallel(
        lexical=RunnableLambda(lexical_search),
        semantic=semantic_retriever,
    )
    # str -> dict[str, list[Document]]. Both branches receive the SAME string.
    parallel_results = retrieval.invoke(query, config={"max_concurrency": 2})

    print("Query:", query)
    for label, results in [("Plain Python (sequential)", native_results),
                           ("RunnableParallel", parallel_results)]:
        print(label)
        for branch, matches in results.items():
            print(f"  {branch}: {[document.id for document in matches]}")
    print("Output type:", type(parallel_results).__name__)
    # Comparison of ranked IDs verifies the wrapper preserved the search results.
    same_ids = all(
        [document.id for document in native_results[branch]]
        == [document.id for document in parallel_results[branch]]
        for branch in native_results
    )
    print("Same ranked IDs:", same_ids)


if __name__ == "__main__":
    main()

# Exercise and assessment questions are in this lesson's README.
# Observed local output (semantic rankings can vary with model/runtime):
# Query: CSV download
# Plain Python (sequential)
#   lexical: ['exports', 'csv-errors']
#   semantic: ['exports', 'csv-errors']
# RunnableParallel
#   lexical: ['exports', 'csv-errors']
#   semantic: ['exports', 'csv-errors']
# Output type: dict
# Same ranked IDs: True
