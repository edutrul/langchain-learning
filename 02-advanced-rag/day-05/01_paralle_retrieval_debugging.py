
"""
OBJECTIVE
---------
Compare sequential retrieval against RunnableParallel.

Learn:
- Execute independent retrieval mechanisms concurrently.
- Monitor execution using listeners and timestamps.
- Understand lambda functions and unused parameters.
- Inspect execution metadata through the Run object.
- Measure latency and speedup.
- Verify that concurrency preserves retrieval results.

Requires local Ollama with nomic-embed-text:v1.5.
"""

import os
import re
import time
import threading

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from rank_bm25 import BM25Okapi


# === CONFIGURATION ===

K = 2
MAX_CONCURRENCY = 2

# Simulate external service latency.
# Set both to 0 to measure actual retrieval performance.
LEXICAL_DELAY = 2
SEMANTIC_DELAY = 3

start_time = time.perf_counter()


# === LOGGING ===

def log(message: str) -> None:
    elapsed = time.perf_counter() - start_time
    thread = threading.current_thread().name

    print(f"[{elapsed:6.3f}s] [{thread}] {message}", flush=True)


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def main() -> None:

    documents = [
        Document(
            id="exports",
            page_content="Download CSV reports from the exports screen.",
            metadata={"source": "exports.txt"}
        ),
        Document(
            id="csv-errors",
            page_content="CSV import errors appear in the upload log.",
            metadata={"source": "imports.txt"}
        ),
        Document(
            id="retention",
            page_content="Exported reports expire after seven days.",
            metadata={"source": "retention.txt"}
        ),
        Document(
            id="passwords",
            page_content="Reset your password using an email link.",
            metadata={"source": "passwords.txt"}
        ),
        Document(
            id="billing",
            page_content="Invoices are available on the billing page.",
            metadata={"source": "billing.txt"}
        ),
    ]


    # === LEXICAL SEARCH ===

    bm25 = BM25Okapi([
        tokenize(document.page_content)
        for document in documents
    ])

    def lexical_search(query: str) -> list[Document]:

        time.sleep(LEXICAL_DELAY)

        scores = bm25.get_scores(tokenize(query))

        ranked_indices = sorted(
            range(len(documents)),
            key=lambda index: scores[index],
            reverse=True
        )

        return [
            documents[index]
            for index in ranked_indices
            if scores[index] > 0
        ][:K]


    # === SEMANTIC SEARCH ===

    log("Building vector store...")

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text:v1.5"
    )

    store = InMemoryVectorStore(embeddings)

    store.add_documents(
        documents,
        ids=[document.id for document in documents]
    )

    semantic_retriever = store.as_retriever(
        search_kwargs={"k": K}
    )

    # Warm up Ollama before measuring retrieval performance.
    semantic_retriever.invoke("CSV download")

    log("Indexes ready")


    # === RUNNABLES AND OBSERVABILITY ===

    # with_listeners() accepts:
    #
    # Callable[[Run], None]
    # Callable[[Run, RunnableConfig], None]
    # None
    #
    # Run is the class; run is a parameter receiving its instance.
    # The parameter name is chosen by the developer.
    #
    # run: Use when accessing the object's properties.
    #   _: Use when intentionally ignoring the parameter.
    #
    # lambda creates an anonymous Python function.
    # RunnableLambda adapts a Python function into a Runnable.

    lexical = RunnableLambda(lexical_search).with_listeners(

        # Use "run" because we access the execution ID.
        on_start=lambda run: log(
            f"START Lexical Search | ID: {run.id}"
        ),

        # Use "_" because we only need a static message.
        on_end=lambda _: log("END Lexical Search"),

        # Use "run" because we access error information.
        on_error=lambda run: log(
            f"ERROR Lexical Search | Error: {run.error}"
        )
    )


    # BaseRetriever already inherits Runnable capabilities.
    # No additional RunnableLambda adapter is needed.

    def semantic_start(run) -> None:
        """Named listener for multiple statements."""

        log(f"START Semantic Search | ID: {run.id}")
        log(f"Semantic Input: {run.inputs}")

        # Artificial latency for educational purposes.
        # Avoid blocking listeners in production.
        time.sleep(SEMANTIC_DELAY)

    semantic = semantic_retriever.(

        # Pass the function without executing it.
        on_start=semantic_start,

        # Ignore the Run instance intentionally.
        on_end=lambda _: log("END Semantic Search"),

        # Access the Run instance for error details.
        on_error=lambda run: log(
            f"ERROR Semantic Search | Error: {run.error}"
        )
    )

    query = "CSV download"


    # === CASE 1: SEQUENTIAL RETRIEVAL ===

    print("\n=== CASE 1: SEQUENTIAL ===")

    start = time.perf_counter()

    native_results = {
        "lexical": lexical.invoke(query),
        "semantic": semantic.invoke(query),
    }

    sequential_duration = time.perf_counter() - start

    log(f"Sequential duration: {sequential_duration:.4f}s")


    # === CASE 2: CONCURRENT RETRIEVAL ===

    print("\n=== CASE 2: RUNNABLE PARALLEL ===")

    # Same input, multiple independent Runnables.
    # invoke() uses thread-based concurrent execution.
    # ainvoke() uses asynchronous execution.

    retrieval = RunnableParallel(
        lexical=lexical,
        semantic=semantic
    )

    start = time.perf_counter()

    parallel_results = retrieval.invoke(
        query,
        config={"max_concurrency": MAX_CONCURRENCY}
    )

    parallel_duration = time.perf_counter() - start

    log(f"Concurrent duration: {parallel_duration:.4f}s")


    # === COMPARE RESULTS ===

    print("\n=== RETRIEVAL RESULTS ===")
    print("Query:", query)

    for label, results in [
        ("Sequential", native_results),
        ("RunnableParallel", parallel_results)
    ]:

        print(label)

        for branch, matches in results.items():
            print(f"  {branch}: {[doc.id for doc in matches]}")


    # Verify that concurrency preserved the ranked results.
    same_ids = all(
        [doc.id for doc in native_results[branch]]
        == [doc.id for doc in parallel_results[branch]]
        for branch in native_results
    )

    print("Same ranked IDs:", same_ids)


    # === PERFORMANCE COMPARISON ===

    speedup = sequential_duration / parallel_duration

    reduction = (
        (sequential_duration - parallel_duration)
        / sequential_duration
    ) * 100

    print("\n=== PERFORMANCE ===")

    print(f"Sequential:  {sequential_duration:.4f}s")
    print(f"Concurrent:  {parallel_duration:.4f}s")
    print(f"Speedup:     {speedup:.2f}x")
    print(f"Reduction:   {reduction:.2f}%")


if __name__ == "__main__":
    main()


# === ARCHITECTURE ===
#
#                 Query
#                   |
#            RunnableParallel
#              /          \
#         Lexical        Semantic
#           BM25          Vector
#              \          /
#             dict[str, list[Document]]
#                       |
#                    RRF (next lesson)
#
# RunnableLambda adapts native Python functions.
# BaseRetriever already inherits Runnable capabilities.
# RunnableParallel sends the same input to multiple branches.
#
# === RUN OBJECT ===
#
# run.id         -> Unique execution identifier.
# run.name       -> Execution name.
# run.inputs     -> Input data.
# run.outputs    -> Output data.
# run.error      -> Error information.
# run.start_time -> Execution start time.
# run.end_time   -> Execution end time.
#
# Use "run" when accessing execution information.
# Use "_" when the received parameter is intentionally unused.
#
# === PRODUCTION ===
#
# Useful for hybrid search across independent services.
# Each branch can have independent retries and fallbacks.
#
# Advantages:
# - Concurrent retrieval.
# - Independent search implementations.
# - Potential latency reduction.
# - Execution-level observability.
#
# Considerations:
# - Concurrency introduces overhead and resource consumption.
# - Simulated latency is not a production benchmark.
# - Avoid blocking operations inside listeners.
# - Prefer structured logging over print().
# - Sanitize sensitive inputs and outputs before logging.
#
# === EXERCISES ===
#
# 1. Run with MAX_CONCURRENCY = 2.
# 2. Change MAX_CONCURRENCY to 1.
# 3. Set both delays to 0 and measure actual performance.
# 4. Compare thread names and execution timestamps.
# 5. Inspect run.id and run.inputs.
# 6. Replace an unused "run" parameter with "_".
# 7. Experiment with independent with_retry() policies.
