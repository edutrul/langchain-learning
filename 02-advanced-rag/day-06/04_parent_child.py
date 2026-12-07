"""Search small child Documents, return their larger parent Documents."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings


def resolve_parents(children: list[Document], parents: dict[str, Document]) -> list[Document]:
    """Deduplicate parent IDs while preserving their first child-hit order."""
    parent_ids = list(dict.fromkeys(child.metadata["parent_id"] for child in children))
    # A missing parent is a broken index: fail visibly instead of inventing content.
    return [parents[parent_id] for parent_id in parent_ids]


def main() -> None:
    # Notice how reports and account simulate the parents for this example.
    parents = {
        "reports": Document(id="reports", page_content="Download CSV reports from the exports screen. "
                            "Exported reports expire after seven days.", metadata={"source": "reports.txt"}),
        "account": Document(id="account", page_content="Reset passwords with an email link. "
                            "Change your display name on the profile page.", metadata={"source": "account.txt"}),
    }
    children = []
    for parent_id, parent in parents.items():
        # Sentence boundaries are sufficient for this tiny synthetic corpus.
        for index, sentence in enumerate(parent.page_content.split(". "), 1):
            children.append(Document(id=f"{parent_id}-{index}", page_content=sentence,
                metadata={"parent_id": parent_id, "source": parent.metadata["source"]}))
    store = InMemoryVectorStore(OllamaEmbeddings(model="nomic-embed-text:v1.5"))
    store.add_documents(children, ids=[child.id for child in children])
    retriever = store.as_retriever(search_kwargs={"k": 2})
    # Native equivalent: resolve_parents(retriever.invoke(query), parents).
    pipeline = retriever | RunnableLambda(lambda hits: resolve_parents(hits, parents))
    query = "How do I download CSV reports and when do reports expire?"
    hits = retriever.invoke(query)
    print("Child IDs:", [child.id for child in hits])
    for document in pipeline.invoke(query):
        print("Parent:", document.id, "Source:", document.metadata["source"])
        print(document.page_content)


if __name__ == "__main__":
    main()

# Observed local child IDs: ['reports-1', 'reports-2']; one parent: reports.
# Parent includes the download and expiry sentences. Semantic ranks may vary.
# Exercise and assessment: this day's README.
