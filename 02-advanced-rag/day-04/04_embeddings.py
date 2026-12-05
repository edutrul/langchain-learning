
"""
OBJECTIVE
---------
Understand LangChain's embedding interface using a local Ollama model.

Learn:
- embed_documents() vs. embed_query().
- Symmetric vs. asymmetric embeddings.
- Why LangChain separates both methods.
- How embeddings are used in production RAG.

Requirements:
- Running Ollama.
- Installed nomic-embed-text:v1.5 model.
- Installed langchain-ollama package.
"""

from langchain_ollama import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")

texts = [
    "The app exports reports as CSV.",
    "Reset your password by email."
]

question = "How can I export a report?"

print("Document texts:", texts)
print("Query:", question)


# === CASE 1: EMBED DOCUMENTS ===

# Input:  list[str]
# Output: list[list[float]]
# Used during indexing.

vectors = embeddings.embed_documents(texts)


# === CASE 2: EMBED QUERY ===

# Input:  str
# Output: list[float]
# Used during retrieval.

query_vector = embeddings.embed_query(question)

print("Embedding implementation:", type(embeddings).__name__)
print("Document vectors:", len(vectors))
print("Document vector dimensions:", len(vectors[0]))
print("Query vector dimensions:", len(query_vector))
print("First coordinate type:", type(query_vector[0]).__name__)
print("Query vector preview:", query_vector[:5])


# === WHY TWO METHODS? ===

# Internally, OllamaEmbeddings implements embed_query() as:
#
# def embed_query(self, text: str) -> list[float]:
#     return self.embed_documents([text])[0]
#
# So why separate them?
#
# Some providers process documents and queries differently.
#
# Symmetric:  Same embedding mechanism for both.
# Asymmetric: Different preprocessing or encoding mechanisms.
#
# The separation is based on responsibility, not input quantity.


# === CASE 3: TASK-SPECIFIC PREFIXES ===

# Nomic recommends different prefixes for indexing and retrieval.
# OllamaEmbeddings does not automatically add them.

document_vectors = embeddings.embed_documents([
    f"search_document: {text}" for text in texts
])

search_vector = embeddings.embed_query(
    f"search_query: {question}"
)

print("\n=== Task-specific embeddings ===")
print("Document vectors:", len(document_vectors))
print("Query dimensions:", len(search_vector))


# === SOFTWARE ARCHITECTURE ===

#           Embeddings (ABC)
#                  |
#       +----------+----------+
#       |          |          |
#     Ollama   HuggingFace   OpenAI
#
# All implement:
# - embed_documents()
# - embed_query()
#
# Abstraction: Common contract.
# Polymorphism: Different implementations, same methods.
# Separation of concerns: Indexing vs. retrieval.


# === ADVANTAGES ===

# - Interchangeable embedding providers.
# - Supports different document/query processing.
# - Supports batch embedding during indexing.


# === DISADVANTAGES / CONSIDERATIONS ===

# - Models may require specific preprocessing.
# - Changing models generally requires reindexing.
# - Equal dimensions do not guarantee vector compatibility.
# - Local models consume hardware resources.


# === PRODUCTION RAG ===

# INDEXING:
# Documents -> Chunking -> embed_documents() -> Vector Store
#
# RETRIEVAL:
# Question -> embed_query() -> Similarity Search
#          -> Relevant Documents -> LLM -> Answer
#
# Use compatible models and appropriate preprocessing
# during both indexing and retrieval.
#
# This exercise only generates embeddings.


# === EXERCISE ===

# 1. Add a third document.
# 2. Predict the vector count and dimensions.
# 3. Explain why embed_query() exists if embed_documents()
#    can also process a single question.
