"""Apply the same metadata constraint BEFORE ranking in both retrieval branches."""

import os
import re

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from rank_bm25 import BM25Okapi


def eligible_documents(documents: list[Document], product: str) -> list[Document]:
    """Native metadata predicate; used before building the lexical index."""
    return [document for document in documents if document.metadata.get("product") == product]


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def main() -> None:
    documents = [
        Document(id="alpha-export", page_content="Download CSV reports in Alpha.",
                 metadata={"product": "alpha", "source": "alpha.txt"}),
        Document(id="alpha-password", page_content="Reset an Alpha password by email.",
                 metadata={"product": "alpha", "source": "alpha.txt"}),
        Document(id="alpha-invoice", page_content="View Alpha invoices on the billing page.",
                 metadata={"product": "alpha", "source": "billing.txt"}),
        Document(id="beta-export", page_content="Download CSV reports in Beta.",
                 metadata={"product": "beta", "source": "beta.txt"}),
    ]
    store = InMemoryVectorStore(OllamaEmbeddings(model="nomic-embed-text:v1.5"))
    store.add_documents(documents, ids=[document.id for document in documents])

    def lexical_search(request: dict) -> list[Document]:
        allowed = eligible_documents(documents, request["product"])
        if not allowed:
            return []
        index = BM25Okapi([tokens(document.page_content) for document in allowed])
        scores = index.get_scores(tokens(request["question"]))
        order = sorted(range(len(allowed)), key=lambda position: scores[position], reverse=True)
        return [allowed[position] for position in order if scores[position] > 0][:2]

    def semantic_search(request: dict) -> list[Document]:
        # This vector store accepts a callable filter, not a SQL/dict filter.
        return store.similarity_search(
            request["question"], k=2,
            filter=lambda document: document.metadata.get("product") == request["product"],
        )

    pipeline = RunnableParallel(
        lexical=RunnableLambda(lexical_search), semantic=RunnableLambda(semantic_search)
    )
    for product in ["alpha", "missing"]:
        result = pipeline.invoke({"question": "CSV download", "product": product})
        print("Product:", product)
        for branch, matches in result.items():
            print(branch, [document.id for document in matches])


if __name__ == "__main__":
    main()

# Observed local output (semantic ordering may vary):
# Alpha lexical ['alpha-export']; semantic ['alpha-export', 'alpha-invoice'].
# Missing product: lexical [] and semantic []. Exercise: this day's README.
