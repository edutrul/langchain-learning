# Day 4 — LangChain retrieval abstractions

## Current lesson: Document as the text-and-metadata container

The problem: your existing retrieval code may represent chunks as dictionaries,
database rows or custom objects. A LangChain component needs a consistent
representation of the text and its associated metadata. `Document` provides
that representation, without replacing your chunking or search algorithms.

We focus on the framework abstraction, not RAG theory. This first exercise
adapts one existing dictionary into a Document and builds a list of two chunks.
All content is synthetic software documentation, unrelated to real policies.
No loader, vector store, database, embedding model or LLM is needed.

```bash
source .venv/bin/activate
python 02-advanced-rag/day-04/01_documents.py
```

## Native Python versus LangChain

A native representation might use keys chosen by your application:

```python
raw_chunk = {
    "text": "The sample app lets users export reports as CSV.",
    "source": "synthetic-notes.txt",
    "chunk_id": "chunk-1",
}
```

Creating the corresponding LangChain object is an explicit adaptation:

```python
from langchain_core.documents import Document

document = Document(
    page_content=raw_chunk["text"],
    metadata={"source": raw_chunk["source"], "chunk_id": raw_chunk["chunk_id"]},
)
```

`Document(...)` constructs a data object in memory. It does not execute a
pipeline. The original dictionary is not magically converted or renamed;
we read its values and supply them to the new object's fields.

| Expression | Python type | Meaning |
| --- | --- | --- |
| `raw_chunk` | `dict` | Your existing representation |
| `document` | `Document` | LangChain's shared chunk representation |
| `document.page_content` | `str` | Text represented by this object |
| `document.metadata` | `dict` | Descriptive information you attach |
| `document.metadata["source"]` | `str` in our example | Source label we supplied |
| `documents` | `list[Document]` | Several chunk objects |

`page_content` can contain a sentence, a chunk or a larger text. Its name does
not require a physical page. Metadata keys such as `source` and `chunk_id`
are our choices, not automatically populated mandatory fields. Our code must
preserve or populate them. A missing key raises KeyError if accessed with
`metadata["source"]`; `.get("source", "unknown")` can provide a fallback.

## Where Document fits in the workflow

```text
Existing chunking/search data
    -> explicit adaptation
    -> Document(page_content=str, metadata=dict)
    -> list[Document] from a retrieval workflow
    -> later: format selected text and source information for the prompt
```

The exercise manually creates the list. This is not a retrieval implementation.
Later lessons will connect loaders, embedding/vector store interfaces and a
retriever, keeping your existing Chonkie/pgvector knowledge and implementations
where appropriate. Dependencies will be added only when that lesson needs them.

## Document is not an AIMessage or run configuration

| Object | Describes | Main information in these lessons |
| --- | --- | --- |
| `Document` | Text used in a retrieval workflow | page_content and source metadata |
| `AIMessage` | The assistant's response in a conversation | content and response/usage information |
| `RunnableConfig` | How an execution is labelled or controlled | tags, execution metadata, concurrency limit |

`Document.metadata` belongs to the text, while `RunnableConfig.metadata`
belongs to an execution. Using the word metadata in both places does not
connect them automatically. A Document also is not itself a vector or a model.

Creating `Document(metadata={"source": "synthetic-notes.txt"}, ...)` does not
read a file or check that the source exists. It stores a label we chose.
Likewise, metadata does not prove factual accuracy or citation validity.
Document fields have no automatic legal/source verification behind them.

## Your independent exercise

Add a third Document with your own synthetic text and a different source label.
Append it to the `documents` list, run, and observe the count and per-chunk
metadata. Keep each chunk_id distinct in your example; this simple container
does not enforce uniqueness of your custom metadata keys across objects.

Then add a metadata key `"section": "exports"` to the first document and print
it without changing page_content. Predict which other documents are affected.
Do not add retrieval or model calls yet.

## Understanding check

1. Does constructing a Document generate an embedding or run a search?
2. Where does the actual chunk text live, and where does its source label live?
3. Why can a retriever return a list of Documents instead of one plain string?

Stop here for feedback. Loaders and the remaining Day 4 interfaces come later.

## Official reference

- [LangChain Document](https://reference.langchain.com/python/langchain-core/documents/base/Document)
