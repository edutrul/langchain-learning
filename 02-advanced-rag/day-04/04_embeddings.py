"""Purpose: use LangChain's embedding interface with real local Ollama vectors.

Requires running Ollama and the installed nomic-embed-text:v1.5 model.
No chat generation or paid API. It does not download a model automatically.
"""

from langchain_ollama import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")
texts = ["The app exports reports as CSV.", "Reset your password by email."]

# embed_documents: list[str] -> list[list[float]], one vector per text.
vectors = embeddings.embed_documents(texts)
# embed_query: str -> list[float], one vector for the query.
query_vector = embeddings.embed_query("How can I export a report?")

print("Embedding implementation:", type(embeddings).__name__)
print("Document vectors:", len(vectors))
print("Document vector dimensions:", len(vectors[0]))
print("Query vector dimensions:", len(query_vector))
print("First coordinate type:", type(query_vector[0]).__name__)

# The Embeddings abstract interface defines these two methods. OllamaEmbeddings
# implements it; code accepting Embeddings can use another compatible provider.
# Use the SAME model/preprocessing for stored and query vectors. Matching vector
# length alone does not establish compatibility between different models.
# Exercise: add a third input text. Predict the vector count and dimensions.

# Observed output from a verified local run (scores/float values may vary):
# Embedding implementation: OllamaEmbeddings
# Document vectors: 2
# Document vector dimensions: 768
# Query vector dimensions: 768
# First coordinate type: float
