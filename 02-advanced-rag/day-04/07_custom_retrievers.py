"""Purpose: wrap existing-style search code in LangChain's BaseRetriever.

The native search is a deliberately simple substring filter, not BM25 or
semantic search. This lesson teaches adaptation, not search quality.

Flow: query (str) -> existing_search -> matches (list[dict])
                 -> one Document per match -> list[Document]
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
    # casefold() returns text suitable for case-insensitive comparison.
    # Keep each whole row whose content contains the query, ignoring case.
    # Build the full matching list first; [:limit] then takes its first items.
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

        # Step 1: find matching rows using the existing search algorithm.
        # Input: query (str), records (list[dict]), limit (int).
        # Output: matches (list[dict]), with at most self.k rows.
        matches = existing_search(query, self.records, self.k)

        # Step 2: convert each matching dictionary into a Document.
        # Document(...) is the first expression in this comprehension:
        # it builds each new item, just like number or {...} did before.
        # This changes the representation; it does not perform another search.
        # Return type: list[Document]. No matches -> an empty list.
        return [
            Document(
                id=row["id"],                       # Keep the row's identifier.
                page_content=row["content"],         # Put its text in page_content.
                metadata={"source": row["source"]}   # Keep the source as metadata.
            )
            for row in matches
        ]


retriever = ExistingSearchRetriever(records=rows, k=1)
query = "export"
print("=== LangChain adapter: str -> list[Document] ===")
print("\nQuery:", query)
print('Results:')
results = retriever.invoke(query)
for document in results:
    print("  Document:", document.page_content)
    print("  Source:", document.metadata["source"])
query = "unrelated"
print("\nQuery:", query)
print("Results:", retriever.invoke(query))

# The adapter changes the interface, not the search algorithm. Your SQL/RRF
# implementation can remain in a native function following this same pattern.
# Exercise: add a third native row and retrieve it through invoke().

# Example terminal output:
# === LangChain adapter: str -> list[Document] ===
# Query: export
# Document: The app exports reports as CSV.
# Source: exports.txt
#
# Query: unrelated
# Results: []
