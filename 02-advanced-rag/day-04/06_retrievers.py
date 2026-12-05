
"""
Objective: Understand Retriever as a Runnable abstraction.

- invoke(): execute one query.
- batch(): execute multiple independent queries.
- k: maximum documents per query.
- max_concurrency: maximum simultaneous executions.

Requires local Ollama with nomic-embed-text:v1.5.
"""

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings


embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")
store = InMemoryVectorStore(embeddings)

store.add_documents([
    Document(
        page_content="The app exports reports as CSV files.",
        metadata={"source": "exports.txt"}
    ),
    Document(
        page_content="Use an email reset link to change a forgotten password.",
        metadata={"source": "passwords.txt"}
    ),
    Document(
        page_content="Users can enable email notifications from their settings.",
        metadata={"source": "notifications.txt"}
    ),
    Document(
        page_content="Exported CSV reports are available for download for seven days.",
        metadata={"source": "retention.txt"}
    ),
    Document(
        page_content="Users can update their profile picture and display name.",
        metadata={"source": "profile.txt"}
    ),
])


# Centralized retrieval configuration.
# Consumers remain independent of the search implementation.
retriever = store.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 1}
)


# === CASE 1: INVOKE ===
# str -> list[Document]

print("=== INVOKE ===")

results = retriever.invoke("How do I reset my password?")

for document in results:
    print("Text:", document.page_content)
    print("Source:", document.metadata["source"])


# === CASE 2: BATCH ===
# list[str] -> list[list[Document]]

print("\n=== BATCH ===")

questions = [
    "How can I export CSV?",
    "How do I reset a password?"
]

groups = retriever.batch(
    questions,
    config={"max_concurrency": 2}
)

print(groups)
print(groups[0])  # Results for question 1.
print(groups[1])  # Results for question 2.


# Equivalent sequential loop (like PHP foreach):
#
# groups = []
# for question in questions:
#     groups.append(retriever.invoke(question))
#
# batch() can execute queries concurrently while preserving
# the original input order in the returned results.


# === CASE 3: PROCESS RESULTS ===

# zip() pairs each question with its corresponding documents.

for question, documents in zip(questions, groups):
    print("\nQuestion:", question)

    for document in documents:
        print("Source:", document.metadata["source"])


# === ARCHITECTURE ===
#
# Runnable
#   -> RunnableSerializable
#       -> BaseRetriever
#           -> VectorStoreRetriever
#
# Retriever adapts VectorStore search to the Runnable interface.
# Supports invoke, batch, retry, fallback and callbacks.


# === PRODUCTION RAG ===
#
# Use invoke() for a single user question.
#
# Use batch() for:
# - Query decomposition into independent subquestions.
# - Multiple search variations of the same question.
# - Evaluating retrieval against many test questions.
#
# Advantages:
# - Agnostic retrieval mechanism.
# - Centralized configuration and concurrency control.
#
# Considerations:
# - Concurrent searches consume more resources.
# - k does not guarantee relevance.
# - max_concurrency is not rate limiting.
#
# Exercise: change k to 2 and add a third question.
