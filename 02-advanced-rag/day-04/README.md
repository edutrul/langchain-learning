# Day 4 — LangChain retrieval abstractions

## Python practice: list comprehensions

Start with [00_list_comprehension.py](00_list_comprehension.py).
The learner confirmed that the first part decides what goes into the new list:

```python
[number * 2 for number in [1, 2, 3]]  # [2, 4, 6]
```

The `for` takes each original value. The first expression produces each new
item. A fixed expression such as `0` produces one zero for each original value.
These examples take a `list[int]` and build a new `list[int]`.

Next, [00_list_comprehension_filter.py](00_list_comprehension_filter.py)
adds one concept: `if` selects which values enter the new list.

```text
Take each number -> Check number > 2 -> Put passing values in the new list
```

Exercise: change `> 2` to `> 3`. Predict the output before running it.
Question: which part decides whether a number is kept?
Learner demonstrated filtering with `range(1, 11)` and `if number > 2`.

### Range shorthand and the next small example

`range(1, 11)` supplies integers from 1 through 10: the start is included,
and the stop is excluded. It returns a `range` object you can iterate over.
To create just the list, use `list(range(1, 11))`.
The filtering script now documents this shorthand alongside the written-out list.

[00_list_comprehension_range.py](00_list_comprehension_range.py) combines
the parts already introduced: take each number, filter it, then calculate
the value to put into the new list.

```text
range(1, 11) -> Keep numbers > 7 -> Multiply each by 2 -> [16, 18, 20]
```

The condition checks the original number, before multiplication.
Exercise: change `number * 2` to `number + 10`. Predict the output, then run it.
Question: does `if number > 7` check the original number or the calculated value?
This combined example is prepared, not yet learner-confirmed.

### From numbers to the retriever's rows

[00_list_comprehension_rows.py](00_list_comprehension_rows.py) is the bridge
to the `Document(...)` comprehension. The problem: search returns dictionaries
with `content` and `source`, but the next component needs a different structure.
This example builds a new dictionary per row and returns the list from a function.
Both conversion functions take `list[dict]` and return a new `list[dict]`.

```text
matches (list of dictionaries)
    -> for each row: read its values
    -> build a dictionary with id, page_content, and nested metadata
    -> return the new list
```

`row["content"]` reads a dictionary value. `{"source": row["source"]}` builds
a new dictionary inside `metadata`. The whole outer dictionary is the first
expression in the comprehension, even though it spans several lines.
The script also shows the equivalent `for` loop with `append`.

In your retriever, replace that dictionary expression with `Document(...)`:
each iteration constructs a Document instead. The comprehension still collects
one item per row, and `return` sends the completed list to the function's caller.
No filtering happens in this comprehension.

Exercise: add a third row, then predict the number of returned items.
Question: which expression builds each new item, and which part repeats it?
Learner confirmed that the dictionary expression occupies the same position
as `number` in the simpler comprehension, then demonstrated both examples:

```python
[{} for number in range(1, 11) if number > 2]
# [{}, {}, {}, {}, {}, {}, {}, {}]

[{"value": number} for number in range(1, 11) if number > 2]
# [{'value': 3}, {'value': 4}, {'value': 5}, {'value': 6},
#  {'value': 7}, {'value': 8}, {'value': 9}, {'value': 10}]
```

Both produce eight items because numbers 3 through 10 pass the condition.
Each iteration creates a separate dictionary. The first expression controls
its contents: `{}` is empty; `{"value": number}` stores the current number.
The rows script includes these runnable examples. Independent modification
of the retriever itself remains unconfirmed.

## Complete Day 4 learning order

You explicitly requested all remaining Day 4 files together. They are prepared
as independent scripts; this does not mark them all understood or completed.
Focus on framework interfaces rather than repeating RAG theory.

| Order | Script | Focus | Service needed |
| --- | --- | --- | --- |
| 1 | [01_documents.py](01_documents.py) | Native chunk -> Document | None |
| 2 | [02_document_loaders.py](02_document_loaders.py) | BaseLoader load/lazy_load | None |
| 3 | [03_text_splitters.py](03_text_splitters.py) | TextSplitter input/output types | None |
| 4 | [04_embeddings.py](04_embeddings.py) | Embeddings interface | Local Ollama |
| 5 | [05_vectorstores.py](05_vectorstores.py) | VectorStore indexing/search | Local Ollama |
| 6 | [06_retrievers.py](06_retrievers.py) | VectorStoreRetriever invoke/batch | Local Ollama |
| 7 | [07_custom_retrievers.py](07_custom_retrievers.py) | Existing-style search -> BaseRetriever | None |
| 8 | [08_chonkie_adapter.py](08_chonkie_adapter.py) | Chonkie -> TextSplitter | None |
| 9 | [09_pgvector_integration.py](09_pgvector_integration.py) | Chonkie + embeddings + SQL retriever | Ollama + PostgreSQL |

## Setup and run

Search examples print the query alongside its results. Other examples use
short input and output labels so terminal runs are easy to follow.

All added dependencies are pinned in the root requirements; requirements-lock.txt
records the full installed environment. From the repository root:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
ollama list
```

Scripts 4, 5, 6 and 9 use the installed local embedding model
`nomic-embed-text:v1.5`. On another machine, explicitly install it with
`ollama pull nomic-embed-text:v1.5` if missing. Scripts do not download models
or enable paid APIs/cloud tracing. If your shell enables tracing, disable it
with `export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false` first.

```bash
python 02-advanced-rag/day-04/02_document_loaders.py
python 02-advanced-rag/day-04/03_text_splitters.py
python 02-advanced-rag/day-04/04_embeddings.py
python 02-advanced-rag/day-04/05_vectorstores.py
python 02-advanced-rag/day-04/06_retrievers.py
python 02-advanced-rag/day-04/07_custom_retrievers.py
python 02-advanced-rag/day-04/08_chonkie_adapter.py
```

Each script is independent, with comments, an exercise and observed output.
File-based examples resolve the shared synthetic fixture relative to __file__,
so file loading does not depend on your terminal directory. None generates
chat answers or uses confidential/legal case data.

For the final integration, start Docker Desktop, then run:

```bash
docker compose -f 02-advanced-rag/day-04/compose.yaml up -d --wait
python 02-advanced-rag/day-04/09_pgvector_integration.py
```

The dedicated learning database binds only to `127.0.0.1:55434`. The public
sample credentials are `learner` / `local_learning_only`, database `day04`.
Initialization enables pgvector in this isolated lab. The Python script writes
synthetic chunks only to a session-local TEMP table with ON COMMIT DROP.
No existing corpus is read or modified. Stop the lab with:

```bash
docker compose -f 02-advanced-rag/day-04/compose.yaml down
```

`DAY04_DATABASE_URL` can select another disposable lab where pgvector is
already enabled. This is separate from other projects' DATABASE_URL settings.
The script does not load .env files or print credentials. Do not target a
production database with a learning exercise.

## Lesson 1: Document as the text-and-metadata container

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

Continue through the prepared files in order when ready; record your own results and questions.

## Lesson 2 — Loaders

**Problem:** native file reading returns str, whereas downstream components
need Documents carrying source information. `LocalTextLoader` implements
BaseLoader.lazy_load to yield Document objects. Inherited load collects them.

```text
list[Path] -> loop over paths -> read_text -> str -> Document per file
loader.load()      -> list[Document]
loader.lazy_load() -> iterator yielding Document
```

`yield` creates a generator interface; it does not make this particular loader
stream the file's bytes. It reads each complete file and yields one
Document per file. Constructing the loader only stores the paths; iteration/load performs
I/O. This custom core loader avoids installing a broad community integration
package for a simple text file.

The example uses three files, making the collection behavior visible:

```text
sample_notes.txt         -> Document 1
sample_notifications.txt -> Document 2
sample_profile.txt       -> Document 3
```

The inherited `load()` is implemented as `list(self.lazy_load())`: it consumes
the iterator completely and returns all three Documents. Calling `lazy_load()`
creates a generator without reading any files. Each `next(iterator)` runs until
the next `yield`, reading one file. The script calls it twice, so the third file
is not read during that second pass. This is a fresh pass: it rereads files,
rather than using the list produced by the earlier `load()` call.

Supporting multiple files is our custom design choice. A custom loader can
accept one file or many; BaseLoader does not require a particular file count.

### Why use yield?

The problem: a caller may want to process the first Document before reading
the remaining files. Building a list first would require reading every file
before handing that list back. `yield` lets us deliver one Document and pause.

Because this function contains `yield`, Python makes it a generator function.
Calling it returns a generator object (an iterator), without running its body.
`next(iterator)` starts or resumes that body. At `yield Document(...)`, Python
hands the Document to the caller and preserves the function's local variables
and loop position. The next request resumes immediately after that `yield`.

```text
next(iterator) -> read file 1 -> yield Document 1 -> pause
next(iterator) -> resume -> read file 2 -> yield Document 2 -> pause
next(iterator) -> resume -> read file 3 -> yield Document 3 -> pause
next(iterator) -> loop ends -> StopIteration
```

A `for` loop handles StopIteration automatically. Calling `next()` yourself
after exhaustion raises that exception unless you provide a default value.

Compare these statements inside the loop:

| Statement | What happens |
| --- | --- |
| `return Document(...)` | Ends the function at the first file; cannot resume the loop. |
| `yield Document(...)` | Produces one Document and pauses; the next request resumes the loop. |

Using `return Document(...)` instead of `yield` would also break this
`lazy_load()` contract: it must return an iterator yielding Documents.
`yield` is a convenient Python way to implement that contract; other iterator
implementations are possible.

This gives the caller a choice: consume Documents one at a time with
`lazy_load()`, or collect them all using `load()`. The inherited `load()` calls
`list(self.lazy_load())`, which repeatedly requests items until exhaustion.
It therefore retains every Document in the returned list. Lazy iteration can
avoid collecting the whole corpus, provided the caller does not retain all
the results. Our loader still reads each individual file completely.

Exercise: add a fourth synthetic .txt fixture and append its path to `paths`.
Predict the reading messages before running the script.

Understanding check:

1. Why does `load()` read all files even though our method uses `yield`?
2. If you call `next(iterator)` a third time, which file will it read?
3. Does this loader split text or generate embeddings?

## Lesson 3 — Splitters

Use the actual RecursiveCharacterTextSplitter to compare method contracts:

| Method | Input | Output |
| --- | --- | --- |
| split_text | str | list[str] |
| split_documents | list[Document] | list[Document] |
| create_documents | list[str] plus optional metadata | list[Document] |

`length_function=len` measures characters, not model tokens. split_documents
preserves source metadata. add_start_index adds character start offsets.
Chunks may be shorter than the maximum because the splitter prefers separators.

Exercise: change chunk_size to 80 and inspect every chunk's source/start index.
Questions: which method carries metadata? Is chunk_size=120 a token count here?

## Lesson 4 — Embeddings

Embeddings is the abstract contract. OllamaEmbeddings implements it locally,
separately from ChatOllama. These methods return numbers, not an AIMessage:

```text
embed_documents(list[str]) -> list[list[float]]
embed_query(str)           -> list[float]
```

The verified local model returned two document vectors of 768 dimensions and
a query vector of the same dimension. That size is model-specific, not a
universal LangChain rule. Use the same model and preprocessing for stored and
query vectors: matching dimensions alone does not make different models compatible.

Exercise: add a third input string. Questions: which list length changes?
Does embed_query itself search the vector store?

## Lesson 5 — Vector stores

InMemoryVectorStore implements VectorStore. It embeds Documents on
add_documents and returns stored IDs. It embeds the query on
similarity_search_with_score, returning list[tuple[Document, float]].

This implementation returns cosine similarity: **larger is closer**. Other
stores can expose distances or different score conventions. The index lives
only in the Python process and is rebuilt on each run. Sources and scores are
printed without generating an answer. These are real local embeddings.

Exercise: request k=1 and search for password reset. Questions: where is the
query embedded? Does constructing an empty store index Documents automatically?

## Lesson 6 — Retrievers

`store.as_retriever(search_kwargs={"k": 1})` creates a VectorStoreRetriever
wrapping the store's search behind the familiar Runnable interface:

```text
retriever.invoke(str)      -> list[Document]
retriever.batch(list[str]) -> list[list[Document]]
```

The retriever selects content rather than generating a response. It normally
returns Documents without a separate score tuple. Search k belongs in
search_kwargs; execution tags, callbacks and concurrency belong in RunnableConfig.
The example's batch uses max_concurrency=1 for a simple local demonstration.

Exercise: change k to 2. Questions: why is batch output nested? Why is invoke's
output different from ChatOllama.invoke?

## Lesson 7 — Custom retriever around existing code

### Reading the native search expression

```python
return [
    row
    for row in records
    if query.casefold() in row["content"].casefold()
][:limit]
```

The inputs are `query: str`, `records: list[dict]`, and `limit: int`.
The result is a `list[dict]` containing matching rows.

1. `for row in records` visits each dictionary.
2. `if ...` keeps rows whose content contains the query, ignoring case.
3. The first `row` puts the whole matching dictionary into the new list.
4. `[:limit]` takes the first `limit` items from that list.
5. `return` sends the resulting list to the function's caller.

`casefold()` returns a new string suitable for case-insensitive comparison;
it leaves the original string unchanged. For example, `"EXPORT".casefold()`
returns `"export"`, and `"Export reports as CSV.".casefold()` returns
`"export reports as csv."`. The `in` operator checks whether the first string
occurs inside the second. Unlike exact equality, the entire content does not
need to equal the query. Compared with `lower()`, `casefold()` handles more
Unicode cases: `"Straße".casefold()` returns `"strasse"`.

`[:limit]` is list slicing: start at the beginning and stop before index
`limit`. For example:

```python
["a", "b", "c", "d"][:2]  # ["a", "b"]
```

With a positive limit of 2, the search returns at most two matching rows,
in their original order. It checks all records and builds the full matching
list before slicing; it does not stop searching after the second match.
The new list contains the original row dictionaries, rather than copies.

```text
records -> Filter by case-insensitive substring -> Matching list
        -> Take first limit items -> Return list
```

Exercise: add a second row containing `export`, search for `EXPORT`, and
compare limits of 1 and 2. Question: does slicing happen before or after
the matching list is built?

### Adapting the returned rows

Keep native search separate and adapt its returned rows into Documents:

```text
invoke(query)
    -> framework execution/config/callbacks
    -> _get_relevant_documents(query, run_manager=...)
    -> existing_search(query, rows, limit)
    -> native rows converted to list[Document]
```

Implement the protected hook; call public invoke so LangChain manages its
execution lifecycle. run_manager carries that execution context. This adapter
accepts it without emitting nested events. BaseRetriever has Pydantic fields,
so records and k are declared fields, with a positive-value constraint on k.

The stand-in search uses substring matching, not BM25, semantic search or your
prior private implementation. This isolates the adapter contract. Your SQL,
RRF or other existing search code can remain inside its native function and
use the same row-to-Document adaptation. No matches return an empty list.

Exercise: add another native row and retrieve it. Questions: does the adapter
change the search algorithm? Which method should callers use?

## Lesson 8 — Chonkie through TextSplitter

ChonkieTextSplitter implements split_text by calling real Chonkie and extracting
each Chunk.text. Inherited split_documents carries the parent metadata:

```text
TokenChunker.chunk(str) -> list[Chunk]
adapter.split_text(str) -> list[str]
adapter.split_documents(list[Document]) -> list[Document]
```

The character tokenizer avoids downloading a tokenizer/model for this small
interface demo. It can split words; this is not a semantic-quality chunking
configuration. This minimal adapter carries text and parent metadata, not
all Chonkie-specific fields such as token_count or offsets automatically.

Exercise: map Chonkie chunks directly to Documents while preserving token_count
in metadata. Questions: which method supplies the algorithm? Which supplies
metadata propagation?

## Lesson 9 — Live Chonkie + pgvector + BaseRetriever

This script connects actual libraries in the isolated database. The native SQL
query is kept visible, rather than migrating data into a managed framework
schema. It demonstrates adapting an existing-style pgvector implementation,
using synthetic data rather than importing a previous project's corpus.

```mermaid
flowchart TD
    Text["Synthetic UTF-8 text"] --> Chonkie["Chonkie TokenChunker"]
    Chonkie --> Docs["Documents with source metadata"]
    Docs --> Embed["Local OllamaEmbeddings"]
    Embed --> Store["PostgreSQL temporary table and pgvector"]
    Query["Query string"] --> Retriever["PgvectorRetriever.invoke"]
    Retriever --> QueryEmbed["embed_query with same model"]
    QueryEmbed --> SQL["Bound SQL cosine-distance query"]
    Store --> SQL
    SQL --> Result["list of Documents with sources and distances"]
```

The script embeds chunks, derives dimensions from the actual vector length,
registers pgvector's psycopg adapter, creates a TEMP table, and inserts synthetic
rows. The table's vector dimension is an integer from len(vector), not a
user-controlled SQL fragment. Text, metadata, query vector and limit are
bound values. Jsonb adapts metadata; numpy arrays carry vector values.

PgvectorRetriever accepts a live connection plus an Embeddings implementation.
It embeds the query, orders native rows with the pgvector `<=>` operator, and
converts those rows into Documents. Here scores are cosine distances:
**smaller is closer**, unlike InMemoryVectorStore's similarity scores. Metadata
keeps the source and distance attached to the result; it does not independently
verify citations or factual truth.

The session remains open during retrieval because its temporary table belongs
to that session. Closing/committing removes the table. The connection field
is excluded from representation/serialization. Production pooling, persistent
ingestion and indexes are separate concerns.

To adapt an earlier corpus, map its actual row fields and use the exact model
and preprocessing that produced its vectors. Do not mix this demo's embeddings
into an existing table merely because it also uses pgvector.

Exercise: request k=1 and query about password reset. Questions: why must the
embedding model match? Why would retrieval after closing this session fail?

## Verification and scope

All nine scripts ran successfully with the pinned dependencies. Scripts 4,
5, 6 and 9 used real local Ollama embeddings. Script 9 indexed three temporary
chunks and retrieved two Documents through PostgreSQL. A separate database
check confirmed no demo table remained after its session closed.

Observed output is recorded in source comments. Float scores and close-match
ordering can vary across model/runtime changes. Substring matching and
character tokenization are explicitly labelled teaching simplifications.
No paid API, confidential content, legal citation or chat generation is used.
The final lab is running locally so you can repeat it; stop it with the compose
command above when finished. Earlier databases were not accessed or modified.

## Official references

- [LangChain Document](https://reference.langchain.com/python/langchain-core/documents/base/Document)

- [BaseLoader](https://reference.langchain.com/python/langchain-core/document_loaders/base/BaseLoader)
- [RecursiveCharacterTextSplitter](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter)
- [OllamaEmbeddings](https://docs.langchain.com/oss/python/integrations/embeddings/ollama)
- [InMemoryVectorStore](https://reference.langchain.com/python/langchain-core/vectorstores/in_memory/InMemoryVectorStore)
- [BaseRetriever](https://reference.langchain.com/python/langchain-core/retrievers/BaseRetriever)
- [Chonkie TokenChunker](https://docs.chonkie.ai/oss/chunkers/token-chunker)
- [pgvector psycopg integration](https://github.com/pgvector/pgvector-python#psycopg-3)
