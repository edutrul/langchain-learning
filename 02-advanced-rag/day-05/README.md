# Day 5 — Hybrid retrieval composition

For a minimal `prompt | model` example, open
[00_prompt_model.py](00_prompt_model.py).

## Supporting examples — reading order

The `00_` files are small supporting examples. Use this order rather than
alphabetical order. Filenames describe the concept each example demonstrates.
Study one example at a time and pause until it makes sense.

| Order | File | Focus |
| --- | --- | --- |
| 1 | [00_pipe_plain_python.py](00_pipe_plain_python.py) | How `__or__` gives `\|` its behavior |
| 2 | [00_dunder_methods.py](00_dunder_methods.py) | Other special methods, one example at a time |
| 3 | [00_preparing_messages.py](00_preparing_messages.py) | Fill a prompt without calling an LLM |
| 4 | [00_free_response.py](00_free_response.py) | A model response as an `AIMessage` |
| 5 | [00_prompt_model.py](00_prompt_model.py) | Connect prompt and model with `\|`, or call them explicitly |
| 6 | [00_sequence_composition.py](00_sequence_composition.py) | Compare `\|`, `.pipe()`, and `RunnableSequence` using arithmetic |
| 7 | [00_runnable_parallel.py](00_runnable_parallel.py) | Give the same input to two parallel functions |
| 8 | [00_free_response_as_json.py](00_free_response_as_json.py) | JSON content inside a model message |
| 9 | [00_structured_output.py](00_structured_output.py) | Prompt, generated values, and a validated `Relevance` object |
| 10 | [00_structured_relevance_scales.py](00_structured_relevance_scales.py) | Inspect raw JSON, parsed fields, and the schema |
| 11 | [00_structured_query_analysis.py](00_structured_query_analysis.py) | Apply structured output to query metadata |
| 12 | [00_zip.py](00_zip.py) | Pair documents with their generated grades |
| 13 | [00_zip_additional_examples.py](00_zip_additional_examples.py) | Additional `zip()` practice |
| 14 | [00_dictionary_unpacking.py](00_dictionary_unpacking.py) | Combine dictionary fields |
| 15 | [00_iterable_unpacking.py](00_iterable_unpacking.py) | Unpack an iterable |
| 16 | [00_copy.py](00_copy.py) | Copy objects before changing metadata |
| 17 | [00_sorted.py](00_sorted.py) | Order results using a sorting key |
| 18 | [00_assign_independent_fields.py](00_assign_independent_fields.py) | Add fields while preserving the input state |
| 19 | [00_assign_dependent_fields.py](00_assign_dependent_fields.py) | Use a field created by an earlier assign step |

For a focused placeholder example, use
[05_prompt_placeholder_filling.py](05_prompt_placeholder_filling.py) after
the assign examples. It shows `dict -> enriched dict -> StringPromptValue`,
without calling a model. Predict which dictionary keys fill `{question}`,
`{context}`, and `{sources}` before running it.

For a more verbose version of the first retrieval exercise, use
[01_parallel_retrieval_debugging.py](01_parallel_retrieval_debugging.py).

### Where do `score` and `reason` come from?

Start with the problem: later Python code needs a numeric score it can sort by,
and a reason it can display. A free-form paragraph is harder to consume.

There are three separate responsibilities:

1. **Prompt:** tells the LLM to judge how directly a passage answers a question.
2. **`Relevance`:** our Pydantic class defines the required fields and constraints.
3. **LLM:** generates the actual values for those fields.

```text
Question + passage + scoring instructions
                    |
        LLM generates JSON using the supplied schema
                    |
     {"score": 3, "reason": "The passage directly answers the question."}
                    |
        LangChain parses; Pydantic validates
                    |
          Relevance(score=3, reason="...")
```

The JSON above is illustrative. `Relevance` does not calculate a score. The LLM
judges it; validation checks the fields and constraints, not whether that judgment
is correct. A validation failure can raise an error.

`model.with_structured_output(Relevance, method="json_schema")` creates a wrapper
that supplies the schema to Ollama and parses the generated response. It does
not make a model request until invoked. By default, this Pydantic schema makes
the wrapper return a `Relevance` instance; `include_raw=True` instead returns a
dictionary with `raw`, `parsed`, and `parsing_error`.

Exercise: in `00_structured_output.py`, replace the passage with a sentence about
password resets. Predict the score, run the example, and inspect the model's
reason. The prediction is not a guaranteed model result.

Assessment: who generates `score`? What does Pydantic check? How does the return
type differ between a regular model call and the structured wrapper?

Reference: [ChatOllama structured output](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama/with_structured_output).

All six exercises were prepared at your explicit request. Follow them in order;
preparation and mentor execution do not mark them learner-completed. Day 6 is
also [prepared separately](../day-06/README.md).

| Order | Script | New composition problem | Services |
| --- | --- | --- | --- |
| 1 | [01_parallel_retrieval.py](01_parallel_retrieval.py) | One input, two result lists | Ollama embeddings |
| 2 | [02_rrf.py](02_rrf.py) | Merge ranked lists by stable ID | None |
| 3 | [03_metadata_filtering.py](03_metadata_filtering.py) | Scope both indexes before ranking | Ollama embeddings |
| 4 | [04_reranking.py](04_reranking.py) | Score query-passage relevance after retrieval | Ollama chat |
| 5 | [05_question_and_context.py](05_question_and_context.py) | Carry the question alongside context and sources | None |
| 6 | [06_hybrid_pipeline.py](06_hybrid_pipeline.py) | Compose the complete hybrid answer flow | Ollama embeddings + chat |

Each script is independent: Run it directly in the IDE, in any working directory,
using the existing `.venv` interpreter. No script imports another lesson script.
Chat examples use the already installed `gemma3:4b`; embeddings use
`nomic-embed-text:v1.5`. No additional dependencies beyond Lesson 1 are needed.

## Lesson 1 — One query, two retrieval branches

The problem: your BM25 search function and semantic retriever have separate
implementations. You want to call both with one question and keep their ranked
results under predictable names so a later component can consume them.

You already know BM25 and semantic search. Here the new concept is their
composition through LangChain's `RunnableParallel`.

```text
                         query: str
                             |
                      RunnableParallel
                       /           \
              same query         same query
                   |                 |
             RunnableLambda     VectorStoreRetriever
             lexical_search     semantic retrieval
                   |                 |
            list[Document]     list[Document]
                       \           /
                    dictionary of results
           {"lexical": [...], "semantic": [...]}
```

Both result lists stay separate. Ranking fusion is Lesson 2. This first step
performs no generation or reranking.

## Run

Open [01_parallel_retrieval.py](01_parallel_retrieval.py) and use Run in your IDE
with the project's `.venv` interpreter, or run from the repository root:

```bash
rtk proxy .venv/bin/python 02-advanced-rag/day-05/01_parallel_retrieval.py
```

Ollama must be running with `nomic-embed-text:v1.5` installed, as in Day 4.
The only new dependency is `rank-bm25==0.2.2`, recorded in the root requirements
files. To install the project's requirements on a fresh environment:

```bash
rtk proxy .venv/bin/python -m pip install -r requirements.txt
```

The script uses five synthetic documents and an in-memory index. PostgreSQL is
not required. Cloud tracing is disabled in the script before LangChain imports.
All embeddings are generated by local Ollama; no model download is performed.

## Plain Python versus LangChain

The script first calls both retrieval implementations directly:

```python
native_results = {
    "lexical": lexical_search(query),
    "semantic": semantic_retriever.invoke(query),
}
```

Python evaluates these values sequentially. The result is a dictionary with two
lists. You can build this architecture with native Python alone; for concurrent
calls, you could submit the functions to `concurrent.futures.ThreadPoolExecutor`.

The LangChain version is:

```python
retrieval = RunnableParallel(
    lexical=RunnableLambda(lexical_search),
    semantic=semantic_retriever,
)
parallel_results = retrieval.invoke(query, config={"max_concurrency": 2})
```

`RunnableLambda` gives the native function the Runnable interface. Pass
`lexical_search`, the function object; `lexical_search(query)` would execute it
immediately and pass its result instead. The semantic retriever already has that
interface, inherited from `BaseRetriever`.

The keyword names `lexical` and `semantic` become output dictionary keys.
`RunnableParallel.invoke` gives the same input to each branch and runs the
synchronous branch calls using an executor. It collects their return values
under those names. This is concurrent scheduling; it does not guarantee lower
latency for a tiny corpus. The BM25 and semantic algorithms are unchanged.

The native baseline and parallel version both execute, so the script searches
twice for comparison. Corpus embeddings are built once; the query is embedded
on each semantic search. In an application, you would choose one execution path.

## Types and internal behavior

| Component | Input | Output | Work performed |
| --- | --- | --- | --- |
| `tokenize` | `str` | `list[str]` | Lowercase and extract word tokens |
| `BM25Okapi` constructor | `list[list[str]]` | BM25 index object | Build corpus statistics |
| `bm25.get_scores` | `list[str]` | NumPy score array | One lexical score per corpus document |
| `lexical_search` | `str` | `list[Document]` | Rank indices, remove zero scores, take up to `k` |
| `store.add_documents` | Documents and string IDs | `list[str]` | Embed and index the corpus once per run |
| Semantic retriever `.invoke` | `str` | `list[Document]` | Embed query and search the in-memory store |
| Wrapped lexical `.invoke` | `str` | `list[Document]` | Call `lexical_search` |
| Parallel `.invoke` | `str` | `dict[str, list[Document]]` in this example | Run both branches and collect results |

The rank-bm25 library leaves preprocessing to us, so corpus and query use the
same tokenizer. Filtering zero scores avoids returning unrelated lexical
documents when there is no token match. Semantic retrieval still returns its
nearest `k` items; this lesson does not set a relevance threshold.

Stable IDs identify the same document in both indexes. A document may appear in
both lists. `RunnableParallel` neither removes duplicates nor adds their scores.

## Observed local output

Verified with the existing local `nomic-embed-text:v1.5` model:

```text
Query: CSV download
Plain Python (sequential)
  lexical: ['exports', 'csv-errors']
  semantic: ['exports', 'csv-errors']
RunnableParallel
  lexical: ['exports', 'csv-errors']
  semantic: ['exports', 'csv-errors']
Output type: dict
Same ranked IDs: True
```

Semantic rankings can vary with the model/runtime. Identical lists in this run
are valid: the branches use different search methods but can agree. Inspect the
password query in the exercise to explore another case. This output verifies
the two implementations preserved the rankings for the shown query; it is not
a retrieval quality or speed benchmark.

## Independent exercise

1. Run the unchanged script and inspect both lists of IDs.
2. Change `query` to `"password reset"`. Predict which branch might return fewer
   than `k` items, then run it and inspect the documents' text.
3. Change `k` to `1` and run again. Explain which functions use that variable.
4. Rename the branch key `lexical` to `bm25` in the parallel constructor. Before
   running, identify the other code that needs to follow this rename for the
   comparison to work.

Do these modifications yourself. Leave the original query available in a comment
so you can return to it.

## Check your understanding

1. Does the semantic branch receive the lexical branch's results, or the query?
2. Why does only the native BM25 function need a `RunnableLambda` wrapper?
3. What is the exact type of `parallel_results["semantic"]`?
4. If both branches return `exports`, how many combined unique results has this
   code computed? Explain what work remains for the fusion step.

Pause and confirm your understanding before studying Lesson 2. Its implementation
is already available because you requested the complete set.

## Lesson 2 — Custom RRF as an LCEL stage

Problem: the parallel stage returns two lists, while the next stage needs one
ranking. [02_rrf.py](02_rrf.py) implements the merge in plain Python and adapts it
with `RunnableLambda`. This is your own function, not a hidden ensemble wrapper.

```text
dict[str, list[Document]] -> reciprocal_rank_fusion -> list[Document]
```

The function accumulates `1 / (c + rank)` by `Document.id`. Ranks begin at 1.
One ID contributes at most once per branch, but can contribute from both
branches. All indexes must use the same ID for the same content. With `c=60`:

- `exports`: lexical rank 2 plus semantic rank 1 gives
  `1/62 + 1/61 = 0.0325224749...`.
- `imports`: lexical rank 1 gives `1/61 = 0.0163934426...`.
- `retention`: semantic rank 2 gives `1/62 = 0.0161290323...`.

The output copies Documents and adds `metadata["rrf_score"]`; inputs are
unchanged. Ties sort by ID. Empty branches contribute nothing; missing IDs
raise an error. The fused score is a rank aggregation score, not a probability.

Native: `reciprocal_rank_fusion(rankings)`. LangChain:
`RunnableLambda(reciprocal_rank_fusion).invoke(rankings)`. The algorithm and types
are identical; the wrapper allows `retrieval | fusion` composition.

Exercise: move `retention` to semantic rank 1, calculate the three scores by
hand, then run it. Add a duplicate inside one branch and inspect its effect.

Assessment: why must deduplication use a shared document ID rather than list
position? Why would simply adding BM25 and cosine scores change the contract?

## Lesson 3 — Metadata constraints in both branches

Problem: searching Alpha documentation must not return Beta passages. Applying
a constraint only after taking the top `k` can discard all candidates even when
eligible passages exist. [03_metadata_filtering.py](03_metadata_filtering.py)
passes a request dictionary to both branches.

```text
{question: str, product: str}
       |                        |
filter corpus -> BM25       filtered vector search
       |                        |
       +-> {lexical: list[Document], semantic: list[Document]}
```

`eligible_documents(list[Document], str) -> list[Document]` is a native list
filter. BM25 statistics are built over that eligible subset for this tiny
example. The semantic branch supplies a `Document -> bool` callable through
`InMemoryVectorStore.similarity_search(filter=...)`. Other stores can have
different filter APIs; this callable is specific to this integration.

Both wrapped functions receive the entire input dictionary, extract its question
and product, and return Documents. The script runs `alpha` and `missing` to show
normal results and two empty branches. Product selection here is a caller input,
not an authorization system; real tenant scope must come from trusted identity.

Exercise: add two Beta documents and query `product="beta"`. Then move the filter
after an unfiltered top-1 search and inspect what changed.

Assessment: what type reaches each branch now? Why should the lexical branch's
metadata constraint match the semantic branch's constraint?

## Lesson 4 — Rerank the candidate set

Problem: a retrieved passage may match CSV terminology while discussing imports
instead of downloads. [04_reranking.py](04_reranking.py) uses the actual local
chat model as a query-passage relevance scorer.

```text
{question, documents}
 -> list[{question, passage}]
 -> scorer.batch(max_concurrency=1)
 -> list[Relevance]
 -> copied Documents sorted by score
```

`ChatPromptTemplate` converts each two-string dictionary to a prompt value.
`ChatOllama.with_structured_output(Relevance, method="json_schema")` requests a
structured local response and parses it into a Pydantic `Relevance` instance.
`score` is constrained to integer 0–3; `reason` is a short string. This validates
shape and range, not scoring quality.

The wrapper `rerank(dict) -> list[Document]` prepares prompts, calls the scorer's
`batch` method, attaches scores to copies, then sorts. `zip(..., strict=True)`
requires the grades and candidates to have equal lengths. Batch results align
with input order. Concurrency 1 serializes local generations. Native Python
could use `[scorer.invoke(item) for item in inputs]`; the LCEL version exposes
the same scoring chain's batching interface.

This is an LLM reranker, not a downloaded cross-encoder. It scores every candidate
and cannot retrieve documents absent from the candidate set. Grades/reasons may
vary, including at temperature zero. Production use requires evaluation of its
latency and relevance judgments.

Exercise: add a passage that says “CSV is a file format” and inspect its grade.
Change the question to password reset and predict which item should rank first.

Assessment: what is the output of the structured model: `AIMessage`, dictionary,
or `Relevance`? Why does this stage follow candidate retrieval?

## Lesson 5 — Preserve the question and format sources

Problem: passing only retrieved text downstream loses the original user question.
[05_question_and_context.py](05_question_and_context.py) keeps a dictionary as
the pipeline state and adds fields with `RunnablePassthrough.assign`.

```text
{question: str, documents: list[Document]}
 -> assign(context, sources)
 -> {question, documents, context: str, sources: list[str]}
```

The native equivalent is `{**request, "context": format_context(documents)}`.
`format_context(list[Document]) -> str` includes `[document-id]`, filename and
text for each passage. Source filenames are deduplicated in first-seen order.
Filenames here are synthetic provenance labels, not external download links.

All fields in one `assign` read the same input dictionary; they cannot consume
each other's newly computed values. If an answer needs the new context, create
a later `assign` stage. The original dictionary is not augmented in place.
Documents are still shared objects, so avoid mutating them downstream.

Exercise: add a third passage from `exports.txt`. Inspect context labels versus
the unique source list. Add a second assign computing `context_length`.

Assessment: why should context formatting happen after ranking and selection?
Why does the original question still exist in the output?

## Lesson 6 — Full hybrid LCEL pipeline

Problem: you need a single callable that takes a question and returns an answer
with inspectable retrieval evidence. [06_hybrid_pipeline.py](06_hybrid_pipeline.py)
combines the previous mechanisms without importing other lesson scripts.

```text
{question, product}
 -> assign(candidates = parallel(filtered BM25, semantic) | RRF)
 -> assign(documents = local LLM rerank, minimum grade 2, top 2)
 -> assign(context = labeled passages)
 -> assign(answer = prompt | local ChatOllama | StrOutputParser)
 -> state containing question, candidates, documents, context, answer
```

The retrieval branch maps `dict -> dict[str, list[Document]]`; fusion maps that
to `list[Document]`. `assign` attaches it as `candidates`. The next stage grades
those candidates against the preserved question. The context stage produces a
string; the answer prompt consumes `{question: str, context: str}` and returns a
prompt value. The chat model returns an `AIMessage`; `StrOutputParser` extracts
its text into `answer: str`. Empty accepted context returns a fixed abstention
without an answer-model call.

Native orchestration would call these functions one by one, carrying the same
dictionary and adding results. The `|` operator creates a `RunnableSequence`:
the output of each stage becomes the next stage's input. Each assign depends on
fields created in earlier stages, so their order matters.

The prompt requests `[document-id]` citations. This is **prompted attribution**,
not evidence validation. The printed source list identifies supplied context;
it does not prove every generated sentence is supported. Day 6 introduces an
explicit evidence contract and a rejection path. Treat the sample app corpus
as the only source; it makes no claims about real products or legal material.

Exercise: switch `product` to `"missing"` and verify deterministic abstention.
Then ask about password reset under Alpha and inspect all intermediate fields.

Assessment: which stage would fail if context and answer were computed in the
same assign call? Which parts of this example use inference, and which parts
are ordinary Python transformations?

## References

- [LangChain RunnableParallel reference](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel)
- [LangChain RunnableLambda reference](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda)
- [LangChain RunnablePassthrough reference](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnablePassthrough)
- [ChatOllama structured output](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama/with_structured_output)
- [LangChain InMemoryVectorStore reference](https://reference.langchain.com/python/langchain-core/vectorstores/in_memory/InMemoryVectorStore)
- [rank-bm25 usage and preprocessing](https://pypi.org/project/rank-bm25/)

## Observed verification of Lessons 2–6

All six scripts ran successfully with the existing project environment. The
table records selected output from that local run, not promised future scores.
Chat grades and wording and semantic ordering may vary.

| Script | Observed result |
| --- | --- |
| 02_rrf.py | IDs `exports, imports, retention`; scores `0.032522, 0.016393, 0.016129`; original metadata unchanged |
| 03_metadata_filtering.py | Alpha lexical: `alpha-export`; Alpha semantic: `alpha-export, alpha-invoice`; missing product: both empty |
| 04_reranking.py | `exports` grade 3; `imports` and `passwords` grade 0 |
| 05_question_and_context.py | Context matched native Python; two unique sources; input keys remained `documents, question` |
| 06_hybrid_pipeline.py | Fused `exports, imports, passwords`; reranking retained `exports`; answer cited `[exports]` |

Observed integrated output:

```text
Original question: How do I download a CSV report?
Fused candidates: ['exports', 'imports', 'passwords']
Reranked context IDs: ['exports']
Context:
[exports] source=exports.txt
Download CSV reports from the exports screen.
Answer: Download CSV reports from the exports screen [exports].
Sources: ['exports.txt']
```

No learner exercise is marked complete by these mentor runs. Deterministic
regression checks and their command are documented in the Day 6 guide.
