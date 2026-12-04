"""Purpose: expose a vector store as a query -> list[Document] Runnable.

The underlying vector store uses real local Ollama embeddings. A retriever
selects documents; it does not generate an assistant answer.
"""

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings

store = InMemoryVectorStore(OllamaEmbeddings(model="nomic-embed-text:v1.5"))
store.add_documents([
    Document(page_content="The app exports reports as CSV.", metadata={"source": "exports.txt"}),
    Document(page_content="Use an email reset link to change a forgotten password.", metadata={"source": "passwords.txt"}),
])

# VectorStore.as_retriever creates a VectorStoreRetriever wrapping the store.
retriever = store.as_retriever(search_type="similarity", search_kwargs={"k": 1})
print("Retriever type:", type(retriever).__name__)
print("=== invoke: str -> list[Document] ===")
results = retriever.invoke("How do I reset my password?")
for document in results:
    print("Text:", document.page_content)
    print("Source:", document.metadata["source"])

print("----")
print("=== batch: list[str] -> list[list[Document]] ===")
groups = retriever.batch(
    ["How can I export CSV?", "How do I reset a password?"],
    config={"max_concurrency": 1},
)
for group in groups:
    print("Result sources:", [item.metadata["source"] for item in group])

# VectorStore has indexing/search APIs. Retriever offers Runnable execution.
# k belongs in search_kwargs, not arbitrarily at the top of RunnableConfig.
# Retrievers normally return Documents without a separate score tuple.
# Exercise: change k to 2. Which nested output lengths change?

# Observed output from a verified local run (scores/float values may vary):
# Retriever type: VectorStoreRetriever
# === invoke: str -> list[Document] ===
# Text: Use an email reset link to change a forgotten password.
# Source: passwords.txt
# ----
# === batch: list[str] -> list[list[Document]] ===
# Result sources: ['exports.txt']
# Result sources: ['passwords.txt']
