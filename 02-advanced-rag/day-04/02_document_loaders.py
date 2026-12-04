"""
LESSON 2 - DOCUMENT LOADERS: EAGER VS. LAZY EVALUATION
====================================================

LEARNING OBJECTIVES
-------------------
1. Understand how BaseLoader standardizes document loading in LangChain.
2. Implement a concrete loader using lazy_load() and Document objects.
3. Understand yield, generators, iterators, and next().
4. Compare eager loading, automatic lazy loading, and manual lazy loading.
5. Understand the architectural patterns and production RAG applications.

PYTHON FUNDAMENTALS: WHAT IS YIELD?
---------------------------------
A function containing yield is a generator function. Calling it creates a
generator object without immediately executing its body. Each next() call
runs the generator until it yields a value, raises an exception, or ends.
At yield, execution is suspended: the generator retains its local variables
and execution position. The next request resumes execution from that point.
When the generator finishes, next() raises StopIteration. A for loop handles
this automatically.

Minimal example (pure Python):

    def numbers():
        yield 1
        yield 2
        yield 3

    iterator = numbers()     # Nothing in the function body runs yet.
    print(next(iterator))    # 1: execution pauses at the first yield.
    print(next(iterator))    # 2: execution resumes and pauses again.
    print(next(iterator))    # 3
    # next(iterator)        # Raises StopIteration.

return terminates an ordinary function; yield produces a value and suspends
its generator. Yield is synchronous here, not asyncio or parallel execution.
A generator does not automatically retain all previously yielded values,
although its own local variables and the caller may keep references to them.

EAGER EVALUATION: loader.load()
-------------------------------
BaseLoader.load() collects the documents into a list. For this loader it is
equivalent to list(loader.lazy_load()). All files are read before the caller
starts processing the returned list.

Advantages:
- Simple to use, index, count, and iterate over repeatedly.
- Convenient for small collections and operations needing all documents.
- May avoid generator resumption overhead during subsequent list iteration.

Disadvantages:
- Retains all returned documents in memory.
- Delays downstream processing until loading completes.
- Reads all files even if the caller only needs the first few.

LAZY EVALUATION: loader.lazy_load()
------------------------------------
Returns an iterator. Our implementation reads one complete file per yielded
Document. The consumer decides when to request the next document.

Advantages:
- Can reduce peak memory by avoiding a full collection of loaded documents.
- Allows downstream processing to begin after the first document is ready.
- Can stop early without reading the remaining files.
- Useful for large or incrementally produced collections.

Disadvantages:
- A generator is normally single-use; create a fresh iterator to repeat it.
- No direct indexing or len() on this generator.
- File-reading errors may arise during iteration, not at generator creation.
- Suspension and resumption add some overhead; lazy is not always faster.
- Memory savings disappear if the consumer accumulates every document.

Automatic consumption: for document in loader.lazy_load(): ...
Manual consumption: iterator = loader.lazy_load(); next(iterator)
Both consume the same generator protocol. A loop is usually more convenient.
Each individual file is still read completely by Path.read_text(); this is
not byte-level streaming. The input list of paths is also held in memory.

SOFTWARE ARCHITECTURE
---------------------
BaseLoader: common abstraction and reusable load() implementation.
LocalTextLoader: concrete implementation adapting filesystem I/O.
Document: standardized container for text and metadata.
Template Method pattern: the inherited load() method defines how to collect
results, delegating document generation to the subclass's lazy_load().
Adapter pattern: LocalTextLoader adapts native Path operations to LangChain.
Polymorphism: callers typed as BaseLoader can use different concrete loaders.

PRODUCTION RAG (RETRIEVAL-AUGMENTED GENERATION)
----------------------------------------------
RAG retrieves relevant external information to provide context to an LLM.
A typical indexing/ingestion pipeline looks like this:

    Source -> Loader -> Document -> Text splitter -> Embeddings -> Vector store

A typical query pipeline looks like this:

    User query -> Retrieval -> Relevant chunks -> Prompt/context -> LLM answer

For large ingestion workloads, prefer incremental loading when supported:

    for document in loader.lazy_load():
        chunks = splitter.split_documents([document])
        vector_store.add_documents(chunks)

This is illustrative pseudocode: splitter and vector_store are intentionally
not initialized in this lesson. Many vector stores embed documents internally.
In production, bounded batches may improve embedding throughput; also consider
retry handling, stable source IDs, deduplication, logging, and checkpoints.
Do not accumulate all documents or chunks unnecessarily. Actual peak memory
also depends on file size, parser behavior, batches, and downstream storage.
Use load() when the collection is small or all documents are genuinely needed.
Use lazy_load() with a for loop for incremental ingestion. Use next() for
fine-grained control or early stopping. Neither approach is universally faster.

THIS EXERCISE
-------------
Case 1: Read A, B, C, then process A, B, C.
Case 2: Read A, process A, read B, process B, read C, process C.
Case 3: Read/process A and B, then stop without reading C in that iteration.
Each case has its own function so the eager list is not retained by main().
Only reads three existing synthetic UTF-8 fixtures in the data/ directory.
No LLM, embeddings, chunking, retrieval, or network calls are performed.
"""

from pathlib import Path
from collections.abc import Iterator

from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document


class LocalTextLoader(BaseLoader):
    """Each text file becomes one Document."""

    def __init__(self, paths: list[Path]):
        self.paths = paths

    def lazy_load(self) -> Iterator[Document]:
        """Read and yield one document at a time."""
        for path in self.paths:
            print("Reading:", path.name)
            text = path.read_text(encoding="utf-8")
            # Yield one Document and suspend until the next request.
            yield Document(page_content=text, metadata={"source": path.name})


def eager_example(loader: BaseLoader):
    print("\n=== CASE 1: EAGER EVALUATION ===")
    # BaseLoader.load() collects the generator into a list.
    documents = loader.load()
    for document in documents:
        print("Processing:", document.metadata["source"])
    print("Total documents:", len(documents))


def lazy_example(loader: BaseLoader):
    print("\n=== CASE 2: AUTOMATIC LAZY EVALUATION ===")
    # The for loop requests each document automatically.
    for document in loader.lazy_load():
        print("Processing:", document.metadata["source"])


def manual_lazy_example(loader: LocalTextLoader):
    print("\n=== CASE 3: MANUAL LAZY EVALUATION ===")
    iterator = loader.lazy_load()
    print("Generator created. No files read yet.")
    first = next(iterator)
    print("Processing:", first.metadata["source"])
    second = next(iterator)
    print("Processing:", second.metadata["source"])
    print("Stopped. Third file was not read.")
    # This concrete loader returns a generator, which supports close().
    iterator.close()


def main():
    data_dir = Path(__file__).parent / "data"
    paths = [
        data_dir / "sample_notes.txt",
        data_dir / "sample_notifications.txt",
        data_dir / "sample_profile.txt",
    ]
    loader = LocalTextLoader(paths)
    eager_example(loader)
    lazy_example(loader)
    manual_lazy_example(loader)


if __name__ == "__main__":
    main()


# UNDERSTANDING CHECK
# 1. Why does creating the iterator not read any files?
# 2. Why does load() read all three files before processing begins?
# 3. Why does a for loop not require explicit next() calls?
# 4. Why does lazy loading not guarantee low memory for a huge single file?
# 5. What happens if you wrap lazy_load() in list()?
# 6. Which strategy would you choose to ingest 10,000 files, and why?
