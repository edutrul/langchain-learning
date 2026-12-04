"""Purpose: wrap existing-style search code in LangChain's BaseRetriever.

The native search is a deliberately simple substring filter, not BM25 or
semantic search. This lesson teaches adaptation, not search quality.
"""

from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from pydantic import Field

rows = [
    {"id": "exports", "content": "The app exports reports as CSV.", "source": "exports.txt"},
    {"id": "passwords", "content": "Reset a password with an email link.", "source": "passwords.txt"},
]


def existing_search(query: str, records: list[dict], limit: int) -> list[dict]:
    """Stand-in for your existing search function, returning native rows."""
    if not query.strip():
        return []
    return [row for row in records if query.casefold() in row["content"].casefold()][:limit]


class ExistingSearchRetriever(BaseRetriever):
    """Keep search logic outside the adapter, and convert its rows to Documents."""

    records: list[dict]
    k: int = Field(default=2, ge=1)

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        # This protected hook is called by inherited invoke(). Call invoke()
        # publicly so LangChain manages execution config/callbacks around it.
        matches = existing_search(query, self.records, self.k)
        return [
            Document(id=row["id"], page_content=row["content"], metadata={"source": row["source"]})
            for row in matches
        ]


retriever = ExistingSearchRetriever(records=rows, k=1)
print("Native search output type:", type(existing_search("export", rows, 1)[0]).__name__)
print("=== LangChain adapter: str -> list[Document] ===")
for document in retriever.invoke("export"):
    print("Document:", document.page_content)
    print("Source:", document.metadata["source"])
print("No-match result:", retriever.invoke("unrelated"))

# The adapter changes the interface, not the search algorithm. Your SQL/RRF
# implementation can remain in a native function following this same pattern.
# Exercise: add a third native row and retrieve it through invoke().

# Observed output from a verified local run (scores/float values may vary):
# Native search output type: dict
# === LangChain adapter: str -> list[Document] ===
# Document: The app exports reports as CSV.
# Source: exports.txt
# No-match result: []
