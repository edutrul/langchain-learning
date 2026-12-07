# Day 6 — Advanced RAG workflows

All eight scripts were prepared at your explicit request. Study one at a time;
mentor execution and preparation do not establish learner completion. Each
script has its own synthetic corpus and a `main()` guard; none imports another
lesson or needs PostgreSQL. The examples focus on LangChain composition rather
than repeating retrieval theory you already know.

## Exercise order and prerequisites

| Order | Script | New workflow step | Local services |
| --- | --- | --- | --- |
| 1 | [01_query_rewriting.py](01_query_rewriting.py) | Resolve conversational references into a search query | Ollama chat |
| 2 | [02_multi_query.py](02_multi_query.py) | Search several query variants and deduplicate | Ollama chat + embeddings |
| 3 | [03_contextual_compression.py](03_contextual_compression.py) | Keep relevant sentences within retrieved Documents | None |
| 4 | [04_parent_child.py](04_parent_child.py) | Search children, return their parent Documents | Ollama embeddings |
| 5 | [05_context_selection.py](05_context_selection.py) | Choose ranked context within a budget | None |
| 6 | [06_citation_generation.py](06_citation_generation.py) | Retrieve, generate evidence citations, validate and render | Ollama chat + embeddings |
| 7 | [07_grounding_validation.py](07_grounding_validation.py) | Exercise acceptance and rejection paths explicitly | None |
| 8 | [08_retrieval_evaluation.py](08_retrieval_evaluation.py) | Measure labeled lexical, semantic and hybrid results | Ollama embeddings |

Use your existing `.venv` interpreter in the IDE and Run the chosen file. These
scripts also work from any working directory because their examples are embedded
in the source. A terminal command from the repository root is:

```bash
rtk proxy .venv/bin/python 02-advanced-rag/day-06/01_query_rewriting.py
```

Change the filename for another exercise. Reuse the packages already installed
for Days 4–5; no new packages or model downloads are needed. Chat uses the
already installed `gemma3:4b` and embeddings use `nomic-embed-text:v1.5`.
Start the Ollama application if necessary. Every script disables cloud tracing
before importing LangChain. There are no paid APIs, cloud services, real legal
citations, or confidential data.

Chat model calls have a 120-second client timeout. Model loading can make the
first call slower. Generated rewrites, grades, quotes and rankings can vary;
temperature zero is not an accuracy guarantee. Structured output uses Ollama's
`json_schema` method and Pydantic types, with no tool-calling prerequisite.
If a response violates the schema, Pydantic parsing raises visibly; it does not
silently turn an invalid answer into a valid one.

## Lesson 1 — Query rewriting with preserved input

Problem: “Where can I download them?” has insufficient meaning for standalone
retrieval. [01_query_rewriting.py](01_query_rewriting.py) supplies a small
conversation context and stores the generated search query separately.

```text
{history: str, question: str}
 -> prompt -> local structured model -> SearchQuery
 -> extract .query -> assign search_query
 -> {history, question, search_query: str}
```

`ChatPromptTemplate` consumes two strings and builds a prompt value. The model
returns a validated `SearchQuery` object, whose `query` is a bounded string.
The final `RunnableLambda` extracts that string. `RunnablePassthrough.assign`
adds it while preserving the original question. This example does not retrieve
or answer yet: inspect the rewrite before trusting it downstream.

The native equivalent is `rewritten = rewrite.invoke(request).query`, then
`{**request, "search_query": rewritten}`. LCEL wraps that dataflow without
changing the model's behavior. The rewriting model may introduce drift;
preserving `question` makes comparison possible.

Exercise: replace the context with a discussion of password reset and use
“Where do I get that link?” as the question. Inspect the query, then remove the
context and compare. Keep any uncertainty visible rather than inventing context.

Assessment: which field should the retriever use, and which should the final
answer address? Does a valid `SearchQuery` prove semantic equivalence?

## Lesson 2 — Multi-query retrieval

Problem: one formulation can emphasize only part of a question. In
[02_multi_query.py](02_multi_query.py), a local model proposes two complementary
queries, while the original question remains an additional search input.

```text
question -> QueryVariants(queries: list[str], length 2)
 -> original + variants -> clean/deduplicate -> at most 3 strings
 -> retriever.batch(..., max_concurrency=2)
 -> list[list[Document]] -> unique_documents -> list[Document]
```

One `assign` creates queries, another creates rankings, and a third creates
the union. The retrieval stage needs the previous stage's queries, so these
assignments are sequential. Within retrieval, `batch` handles multiple inputs;
contrast Day 5's `RunnableParallel`, which sends one input to different branches.

`unique_documents(list[list[Document]]) -> list[Document]` is plain Python.
Stable IDs distinguish documents with identical text. It preserves first-hit
order and is a union, not a calibrated ranking. Native retrieval could use
`[retriever.invoke(query) for query in queries]` before the same deduplicator.

Bounded generation prevents an unbounded number of searches. Each semantic
query still requires an embedding and search. The script uses top-1 per query
so you can see what each formulation actually finds. Several variants may
return the same passage; extra queries do not guarantee better recall.

Exercise: compare unique IDs with `k=1` and `k=2`. Inspect the original query's
results before crediting the variants with an improvement. Replace first-seen
union ordering with your Day 5 RRF function as an independent extension.

Assessment: what are the input and output types of `retriever.batch` here?
Why must a union's order not be interpreted as fused relevance scores?

## Lesson 3 — Contextual compression

Problem: a retrieved Document may contain one useful sentence surrounded by
unrelated content. [03_contextual_compression.py](03_contextual_compression.py)
demonstrates a small extractive compression function as an LCEL stage.

```text
{question: str, documents: list[Document]}
 -> keyword sentence extraction -> list[Document]
```

Native `compress(request)` and `RunnableLambda(compress).invoke(request)`
execute the same function. It tokenizes the question, ignores a short explicit
list of common words, splits passages at sentence boundaries, and keeps
sentences sharing a query token. It copies Documents, preserving IDs and source
metadata, and adds a compression-method label. No generated paraphrases or
model call are involved. Documents with no matching sentences are removed.

This is a transparent keyword extractor, not a semantic compressor. It can miss
synonyms and retain sentences with irrelevant shared words. The simple sentence
splitter is suitable for the tiny synthetic English corpus; it does not handle
every abbreviation or writing system. The lesson is the `dict -> Documents`
adapter and provenance preservation.

Exercise: ask “How do I obtain exports?” and inspect what survives. Then try
“CSV download”. Explain the difference before changing the tokenizer or adding
semantic matching.

Assessment: how does compression differ from dropping entire candidates? Why
does the original Document retain its full text after the function returns?

## Lesson 4 — Parent-child retrieval

Problem: small passages are useful search targets, while an answer may need the
surrounding section. [04_parent_child.py](04_parent_child.py) keeps parent text
in a Python dictionary and indexes only child Documents.

```text
query: str -> child retriever -> list[Document(child)]
 -> read metadata.parent_id -> deduplicate parent IDs
 -> dictionary lookup -> list[Document(parent)]
```

The vector store embeds child text, not parent text. Each child's metadata
stores `parent_id` and `source`. `resolve_parents(children, parents)` returns
parents in first-hit order; two hits on one parent yield one parent. Missing
parents raise `KeyError`, exposing an inconsistent index.

Native: `resolve_parents(retriever.invoke(query), parents)`. LCEL:
`retriever | RunnableLambda(lambda hits: resolve_parents(hits, parents))`.
Both take a string and return parent Documents. The script prints child hits
separately, so it performs the child search twice for inspection.

Exercise: change `k=2` to `k=1`, then query password reset. Print the parent ID,
child ID and text separately. Remove a parent dictionary entry to inspect the
failure path, then restore it.

Assessment: what text receives embeddings? Why does returning larger parents
create a context-budget problem even when child retrieval uses a small `k`?

## Lesson 5 — Context selection with an explicit budget

Problem: ranked or expanded parent Documents may exceed the space available
for context. [05_context_selection.py](05_context_selection.py) adds a native
selection policy as a `RunnableLambda`.

```text
{documents: ranked list[Document], max_chars: int}
 -> greedy selection -> {documents: list[Document], context: str, used_chars: int}
```

The selector keeps input ranking order, one passage per source filename, and
unique IDs. It includes citation labels, source headers and separators in its
character count. A passage that does not fit is skipped; later smaller passages
can still be selected. A zero budget yields empty context; a negative budget
raises an error. The result stores the exact formatted context used for counting.

Native `select_context(request)` and its Runnable wrapper produce the same
dictionary. This policy has no model call and no new ranking algorithm.
It uses **characters**, not tokens, and does not model the chat context window.
A production token budget must count the chosen model's entire serialized
prompt, reserve output space and include instructions and the question.
One-per-source is an illustrative diversity policy that may discard useful
passages from one file; it is not universally optimal.

Exercise: reduce `max_chars` until only exports fits. Compute the context length
including the header yourself. Remove the per-source rule and compare selections.

Assessment: why should the loop continue after an oversized passage? What
content besides retrieved context consumes a model's context window?

## Lesson 6 — Citation generation and verified rendering

Problem: asking a model to add a source label does not ensure that source
contains the generated claim. [06_citation_generation.py](06_citation_generation.py)
uses a deliberately extractive contract: the model selects evidence sentences,
and the renderer emits only checked quotes.

```text
{question: str}
 -> assign documents = semantic retrieval
 -> assign context = labeled passages
 -> prompt | structured local model -> CitedAnswer
 -> render_verified(draft, retrieved Documents)
 -> answer: str containing checked quotes + source labels, or abstention
```

`Citation` contains `source_id` and `quote`; `CitedAnswer` contains a list of up
to three citations. Its source ID is a `Literal` restricted to the tiny corpus's
three known IDs, excluding extra brackets. For a changing corpus, build an
allowed-ID schema from the current request's candidates. An ID in the corpus
still must refer to a Document actually retrieved for this request.

The model output is a Pydantic object, not an `AIMessage` or answer string.
`render_verified(CitedAnswer, list[Document]) -> str` checks that each cited
Document exists in this context and contains its quote. It rejects the whole
draft if a citation fails. An empty citation list yields an explicit “I do not
know from these sources.” It only renders quote text and a source map, so no
unchecked model-written answer prose is appended.

Native code could perform `retrieve -> format -> generate -> render` as separate
function calls. The LCEL version uses successive `assign` steps to preserve the
question, Documents, structured draft and final answer for inspection. The
script tries an answerable question and a refund-fee question absent from the
corpus. The latter tests the model's decision to produce an empty list; evidence
existence alone cannot ensure relevance or force correct abstention.

The check establishes quote provenance, not source truth, completeness, or
whether a quoted sentence answers the question. A real source can contain false
information; an authentic quote can be irrelevant or omit necessary context.
Free paraphrase would need a separate entailment assessment and its own error
analysis. No legal-answering claims are made by this synthetic example.

Exercise: add an unsupported fee question and inspect the structured draft.
Then edit a valid draft's quote to invent a number and call `render_verified`
again. Check that the renderer rejects it even if the source ID is real.

Assessment: why does an allowed source ID still need a retrieved-context lookup?
Does a passing quote check establish that an answer is relevant and correct?

## Lesson 7 — Grounding validation failure paths

Problem: a model can attach a true quote to an unsupported claim. In
[07_grounding_validation.py](07_grounding_validation.py), the validator checks
both source evidence and the claim's relationship to that evidence.

```text
{claims: list[Claim], documents: list[Document]}
 -> validate_grounding -> {accepted: bool, errors: list[str], abstain: bool}
```

Each `Claim` carries `text`, `source_id` and `quote` strings. The native function
looks up the cited source, checks evidence presence, then enforces
`claim.text == claim.quote`. That equality is the example's narrow extractive
contract, not a general semantic entailment test. The `RunnableLambda` wrapper
allows insertion after a structured generation stage with the same types.

The five cases are supported extraction, invented source, invented evidence,
an unsupported claim attached to a real quote, and no answer. One failing claim
rejects the draft; an empty claims list abstains and is not labeled accepted.
This script uses deterministic inputs to isolate the validator from model
variability. It complements Lesson 6's actual local generation.

Exercise: put a valid and an invalid claim in the same list. Explain the result.
Then use a truthful paraphrase of the evidence: why does this strict validator
still reject it? Describe what a different contract would require.

Assessment: why is “source exists” insufficient? Which failure paths are schema
validation, and which require application checks after schema parsing?

## Lesson 8 — Retrieval evaluation

Problem: runnable pipelines can execute correctly while retrieving poor
evidence. [08_retrieval_evaluation.py](08_retrieval_evaluation.py) runs real BM25,
local semantic retrieval and rank fusion against five synthetic labeled queries.

```text
(question: str, relevant IDs: set[str])
 -> parallel lexical + semantic -> hybrid RRF
 -> ranked IDs per method -> retrieval_metrics
 -> per-query metrics + answerable averages + no-answer empty-result rate
```

`retrieval_metrics(list[str], set[str], k=2) -> dict` removes duplicate IDs and
uses the first `k` items. Precision@k is relevant hits divided by `k`, including
when fewer items are returned. Recall@k is relevant hits divided by the number
of labeled relevant Documents. MRR@k is the reciprocal rank of the first relevant
item, or zero when none is found. For example, retrieved `[wrong, a]` with
relevant `{a, b}` at `k=2` gives precision `1/2`, recall `1/2` and MRR `1/2`.

For an empty relevant set, recall and MRR are `None` rather than division by
zero or perfect scores. Those cases are excluded from answerable-query means.
Their separate metric is whether retrieval returns no results. This measures
retrieval behavior, not an answer-generation abstention policy. A nearest-neighbor
retriever without a relevance threshold still returns neighbors for nonsense.

The run prints per-query ranked IDs so you can audit each number. All three
methods can tie on an easy corpus; this does not establish hybrid superiority.
The five handpicked queries are an inspectable exercise, not a production
benchmark, held-out test set or evaluation of answer faithfulness. No LangSmith
dataset or hosted evaluation service is enabled.

Exercise: add one paraphrased query and one query requiring both exports and
retention. Label the relevant IDs before running. Compare `k=1` and `k=2`, then
explain a precision/recall tradeoff from actual output.

Assessment: why does a one-item relevant result have precision@2 of `0.5` here?
Why should no-answer queries be reported separately? Which further evaluation
would be needed for generated answers and citations?

## Observed local output

All eight scripts completed successfully in the project environment. Selected
observations follow; generated wording and semantic rankings may vary.

| Script | Observed result |
| --- | --- |
| 01_query_rewriting.py | Original `Where can I download them?`; search query `sample app csv report exports download`; input unchanged |
| 02_multi_query.py | Original query found `retention`; two aspect queries found `exports` and `retention`; union contained both IDs |
| 03_contextual_compression.py | 151 characters reduced to 45; retained the exact download sentence and `manual.txt`; input unchanged |
| 04_parent_child.py | Child hits `reports-1, reports-2` resolved to one `reports` parent containing both sentences |
| 05_context_selection.py | Selected `exports, retention`; exact formatted context length `141 / 180`; zero budget returned no Documents |
| 06_citation_generation.py | Download question produced a checked `[exports]` quote; refund-fee question produced an empty citations list and abstention |
| 07_grounding_validation.py | Only supported extraction accepted; invented source, invented evidence and mismatched claim rejected; empty claims abstained |
| 08_retrieval_evaluation.py | All methods tied on the four answerable examples; lexical returned no results for the unrelated query, semantic and hybrid returned neighbors |

Multi-query output after making the variants target separate question aspects:

```text
Original question: Where can I download exported reports and when do they expire?
Query: Where can I download exported reports and when do they expire? -> ['retention']
Query: report download location -> ['exports']
Query: report expiration policy -> ['retention']
Unique IDs: ['retention', 'exports']
```

Citation output:

```text
Question: How do I download CSV reports?
Retrieved: ['exports', 'retention']
Structured draft: {'citations': [{'source_id': 'exports', 'quote': 'Download CSV reports from the exports screen.'}]}
Download CSV reports from the exports screen. [exports]
Sources: [exports] exports.txt
Question: What is the sample app's refund fee?
Retrieved: ['exports', 'retention']
Structured draft: {'citations': []}
I do not know from these sources.
```

Retrieval evaluation summary:

```text
Summary: answerable-query averages; no-answer cases scored separately
lexical {'precision': 0.5, 'recall': 1.0, 'mrr': 1.0} no-answer empty-result rate: 1.0
semantic {'precision': 0.5, 'recall': 1.0, 'mrr': 1.0} no-answer empty-result rate: 0.0
hybrid {'precision': 0.5, 'recall': 1.0, 'mrr': 1.0} no-answer empty-result rate: 0.0
```

The means describe four tiny answerable cases; the empty-result rate describes
one unrelated query. Neither is an estimate of production performance.

## Regression checks

The repository has deterministic checks for RRF scores and duplicate IDs,
metadata scope, multi-query identity, compression provenance, missing parents,
context budgets, fabricated evidence, unsupported claims and metric arithmetic.
They import lessons without running their `main()` functions, so no model calls
are made. The standard-library suite is also discoverable by pytest.

From the repository root:

```bash
rtk proxy .venv/bin/python -m unittest discover -s tests -v
```

## Official references

- [LangChain RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda)
- [LangChain RunnablePassthrough](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnablePassthrough)
- [LangChain Runnable.batch](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/batch)
- [Ollama structured output through ChatOllama](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama/with_structured_output)
- [LangChain InMemoryVectorStore](https://reference.langchain.com/python/langchain-core/vectorstores/in_memory/InMemoryVectorStore)
- [rank-bm25 implementation](https://github.com/dorianbrown/rank_bm25)

Once each lesson is understood, work through its exercise and discuss its
assessment questions. Day 7 has not been prepared or marked started.
