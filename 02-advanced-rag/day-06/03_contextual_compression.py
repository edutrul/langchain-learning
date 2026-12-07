"""Adapt a deterministic extractive compressor to LCEL; preserve source metadata."""

import os
import re

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda


def compress(request: dict) -> list[Document]:
    """dict(question, documents) -> new Documents containing matching sentences."""
    ignored = {"a", "an", "the", "how", "can", "i", "do", "is", "are", "where"}
    keywords = set(re.findall(r"\w+", request["question"].lower())) - ignored
    compressed = []
    for document in request["documents"]:
        sentences = re.split(r"(?<=[.!?])\s+", document.page_content)
        kept = [sentence for sentence in sentences
                if keywords.intersection(re.findall(r"\w+", sentence.lower()))]
        if kept:
            compressed.append(document.model_copy(update={
                "page_content": " ".join(kept),
                "metadata": {**document.metadata, "compression": "keyword_sentences"},
            }))
    return compressed


def main() -> None:
    documents = [
        Document(id="manual", page_content="Download CSV reports from the exports screen. "
                 "Reset passwords using an email link. The billing page lists invoices.",
                 metadata={"source": "manual.txt"}),
        Document(id="billing", page_content="Invoices appear on the billing page.",
                 metadata={"source": "billing.txt"}),
    ]
    request = {"question": "How can I download CSV reports?", "documents": documents}
    native = compress(request)
    results = RunnableLambda(compress).invoke(request)
    print("Before characters:", sum(len(document.page_content) for document in documents))
    print("After characters:", sum(len(document.page_content) for document in results))
    print("Same text as native:", [document.page_content for document in results] ==
          [document.page_content for document in native])
    for document in results:
        print(document.id, document.metadata["source"], document.page_content)
    print("Original unchanged:", "billing" in documents[0].page_content)


if __name__ == "__main__":
    main()

# Observed: Before characters: 151; After characters: 45.
# Kept: Download CSV reports from the exports screen. (source manual.txt)
# Same text as native: True; Original unchanged: True. Exercise: README.
