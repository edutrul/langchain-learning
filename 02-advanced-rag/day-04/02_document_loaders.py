"""Purpose: adapt file reading to BaseLoader's load/lazy_load interface.

Only reads the synthetic UTF-8 fixture alongside this script. No community
loader package is needed: this small custom loader uses langchain-core.
"""

from pathlib import Path

from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document


class LocalTextLoader(BaseLoader):
    """A minimal loader: one text file becomes one Document, not one per page."""

    def __init__(self, path: Path):
        self.path = path

    def lazy_load(self):
        """Yield Document objects. BaseLoader.load() collects them into a list."""
        text = self.path.read_text(encoding="utf-8")  # Native reading: Path -> str.
        yield Document(page_content=text, metadata={"source": self.path.name})
        # yield makes this a generator function. It emits objects lazily.
        # This implementation still reads the whole ONE file into memory.


path = Path(__file__).parent / "data" / "sample_notes.txt"
loader = LocalTextLoader(path)  # Configuration only: no read yet.
documents = loader.load()       # Inherited method: returns list[Document].
print("Loaded documents:", len(documents))
print("Source:", documents[0].metadata["source"])
print("First line:", documents[0].page_content.splitlines()[0])

print("----")
iterator = loader.lazy_load()  # Iterator, not list[Document].
print("First yielded object:", type(next(iterator)).__name__)

# Exercise: add a second synthetic text file and load it separately.
# Question: is a loader responsible for chunking this file? Not in this example.

# Observed output from a verified local run (scores/float values may vary):
# Loaded documents: 1
# Source: sample_notes.txt
# First line: Exports: The sample app exports reports as CSV files. Users can download a report from the exports screen.
# ----
# First yielded object: Document
