"""Purpose: make a Chonkie chunker usable through LangChain's TextSplitter.

Uses actual Chonkie locally with its character tokenizer: no tokenizer download.
The character choice is a small interface demo, not semantic chunking.
"""

from pathlib import Path

from chonkie import TokenChunker
from langchain_core.documents import Document
from langchain_text_splitters import TextSplitter


class ChonkieTextSplitter(TextSplitter):
    """Adapt Chonkie's chunk objects to the split_text -> list[str] contract."""

    def __init__(self, chunk_size: int = 120):
        super().__init__(chunk_size=chunk_size, chunk_overlap=0)
        self.chunker = TokenChunker(tokenizer="character", chunk_size=chunk_size, chunk_overlap=0)

    def split_text(self, text: str) -> list[str]:
        # Chonkie: str -> list[Chunk]. Each Chunk exposes .text.
        return [chunk.text for chunk in self.chunker.chunk(text)]


path = Path(__file__).parent / "data" / "sample_notes.txt"
original = Document(page_content=path.read_text(encoding="utf-8"), metadata={"source": path.name})
splitter = ChonkieTextSplitter(chunk_size=120)
print("Input file:", path.name)
# Inherited split_documents() invokes OUR split_text() and carries metadata.
documents = splitter.split_documents([original])
print("Chunking implementation:", type(splitter.chunker).__name__)
print("LangChain documents:", len(documents))
for index, document in enumerate(documents, start=1):
    print("Chunk:", index, "| characters:", len(document.page_content))
    print("Source:", document.metadata["source"])
    print("Text:", document.page_content)

# This minimal adapter carries text and parent metadata. It does not transfer
# all Chonkie-specific fields (token_count/start_index/end_index) automatically.
# Character chunk boundaries can split words; that is intentional here.
# Exercise: preserve token_count in metadata using Chonkie's chunk objects.

# Observed output from a verified local run (scores/float values may vary):
# Chunking implementation: TokenChunker
# LangChain documents: 3
# Chunk: 1 | characters: 120
# Source: sample_notes.txt
# Text: Exports: The sample app exports reports as CSV files. Users can download a report from the exports screen.
#
# Retention: T
# Chunk: 2 | characters: 120
# Source: sample_notes.txt
# Text: he sample app retains exported reports for seven days. After seven days, the sample report expires.
#
# Passwords: Users ca
# Chunk: 3 | characters: 62
# Source: sample_notes.txt
# Text: n reset a forgotten password with a reset link sent by email.
