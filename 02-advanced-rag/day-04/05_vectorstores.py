"""Purpose: index Documents and query through a VectorStore interface.

Uses REAL local Ollama embeddings and InMemoryVectorStore (no database).
The index is rebuilt per run and disappears when the Python process ends.
"""

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")
store = InMemoryVectorStore(embeddings)
documents = [
    Document(page_content="Users can export reports as CSV files.", metadata={"source": "exports.txt"}),
    Document(page_content="Exported reports expire after seven days.", metadata={"source": "retention.txt"}),
    Document(page_content="Users reset passwords with an email link.", metadata={"source": "passwords.txt"}),
]

# add_documents: list[Document] -> list[str] of stored IDs. Embeds the text here.
ids = store.add_documents(documents, ids=["exports", "retention", "passwords"])
print("Stored IDs:", ids)

# Query text is embedded by the store. Return: list[tuple[Document, float]].
query = "How can I download a CSV report?"
print("Query:", query)
results = store.similarity_search_with_score(query, k=2)
for document, score in results:
    print("Similarity:", round(float(score), 4))
    print("Text:", document.page_content)
    print("Source:", document.metadata["source"])

# InMemoryVectorStore uses cosine similarity here: larger is more similar.
# Other vector stores may expose distances or other score conventions.
# This is NOT a persistent pgvector index; see 09_pgvector_integration.py.
# Exercise: request k=1, then query about password reset. Inspect the source.

# Observed output from a verified local run (scores/float values may vary):
# Stored IDs: ['exports', 'retention', 'passwords']
# Similarity: 0.7855
# Text: Users can export reports as CSV files.
# Source: exports.txt
# Similarity: 0.4999
# Text: Exported reports expire after seven days.
# Source: retention.txt
