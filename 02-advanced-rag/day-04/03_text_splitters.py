"""Purpose: compare splitter input/output types and metadata propagation.

Uses a real RecursiveCharacterTextSplitter. Focus on the interface, not
chunking theory. chunk_size uses len(), so these are CHARACTER counts.
"""

from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

path = Path(__file__).parent / "data" / "sample_notes.txt"
text = path.read_text(encoding="utf-8")
splitter = RecursiveCharacterTextSplitter(
    chunk_size=120,
    chunk_overlap=0,  # Keep this small interface example easy to inspect.
    length_function=len,
    add_start_index=True,
)

print("=== split_text: str -> list[str] ===")
print("Input file:", path.name)
strings = splitter.split_text(text)
print("Chunks:", len(strings))
print("First item type:", type(strings[0]).__name__)

print("----")
print("=== split_documents: list[Document] -> list[Document] ===")
original = Document(page_content=text, metadata={"source": path.name})
chunks = splitter.split_documents([original])
for chunk in chunks:
    print("Characters:", len(chunk.page_content))
    print("Text:", chunk.page_content)
    print("Metadata:", chunk.metadata)

# split_documents preserves source metadata; add_start_index adds offsets.
# create_documents([text], metadatas=[...]) is another way to create Documents.
# Exercise: change chunk_size to 80 and inspect metadata on EVERY new chunk.

# Observed output from a verified local run (scores/float values may vary):
# === split_text: str -> list[str] ===
# Chunks: 3
# First item type: str
# ----
# === split_documents: list[Document] -> list[Document] ===
# Characters: 106
# Text: Exports: The sample app exports reports as CSV files. Users can download a report from the exports screen.
# Metadata: {'source': 'sample_notes.txt', 'start_index': 0}
# Characters: 111
# Text: Retention: The sample app retains exported reports for seven days. After seven days, the sample report expires.
# Metadata: {'source': 'sample_notes.txt', 'start_index': 108}
# Characters: 80
# Text: Passwords: Users can reset a forgotten password with a reset link sent by email.
# Metadata: {'source': 'sample_notes.txt', 'start_index': 221}
