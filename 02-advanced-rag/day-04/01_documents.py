"""Purpose: represent existing text chunks as LangChain Document objects.

Compare a plain dictionary with Document, then carry two chunks and their
source metadata in a list. No loader, chunker, embedding, search or LLM runs.
All text is synthetic. Source labels are illustrative, not files read here.
"""

from langchain_core.documents import Document

# Native Python representation, like data from your existing chunking code.
raw_chunk = {
    "text": "The sample app lets users export reports as CSV.",
    "source": "synthetic-notes.txt",
    "chunk_id": "chunk-1",
}

print("=== Case 1: native Python dictionary ===")
print("Text:", raw_chunk["text"])
print("Source:", raw_chunk["source"])

# Adapt your existing data to LangChain's shared text-and-metadata container.
# page_content: str, the chunk's actual text. Not necessarily a whole page.
# metadata: dict, descriptive fields you choose (source, chunk_id, etc.).
# These are metadata about the TEXT, not RunnableConfig execution metadata.
document = Document(
    page_content=raw_chunk["text"],
    metadata={"source": raw_chunk["source"], "chunk_id": raw_chunk["chunk_id"]},
)

print("----")
print("=== Case 2: LangChain Document ===")
print("Object type:", type(document).__name__)
print("Text:", document.page_content)
print("Metadata:", document.metadata)
print("Source:", document.metadata["source"])

# A retrieval component can return several Document objects in a list.
# We construct this list manually; no retrieval is performed in this example.
second_document = Document(
    page_content="The sample app keeps exported reports for seven days.",
    metadata={"source": "synthetic-notes.txt", "chunk_id": "chunk-2"},
)
documents = [document, second_document]  # list[Document].

print("----")
print("=== Case 3: list of chunks with their own source metadata ===")
print("Number of documents:", len(documents))
for item in documents:
    print("Chunk:", item.metadata["chunk_id"])
    print("Text:", item.page_content)
    print("Source:", item.metadata["source"])

# Document is a data container, not a retriever, embedding or AIMessage.
# Creating one does not read its source, generate text, search or make API calls.
# Your exercise: add a third Document with a different synthetic source label.
# Predict the count, then run and verify each chunk keeps its own source.

# Verified terminal output:
# === Case 1: native Python dictionary ===
# Text: The sample app lets users export reports as CSV.
# Source: synthetic-notes.txt
# ----
# === Case 2: LangChain Document ===
# Object type: Document
# Text: The sample app lets users export reports as CSV.
# Metadata: {'source': 'synthetic-notes.txt', 'chunk_id': 'chunk-1'}
# Source: synthetic-notes.txt
# ----
# === Case 3: list of chunks with their own source metadata ===
# Number of documents: 2
# Chunk: chunk-1
# Text: The sample app lets users export reports as CSV.
# Source: synthetic-notes.txt
# Chunk: chunk-2
# Text: The sample app keeps exported reports for seven days.
# Source: synthetic-notes.txt
