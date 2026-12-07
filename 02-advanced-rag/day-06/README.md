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

## How these techniques fit together

The seven techniques solve different problems. This is a possible architecture,
not a requirement to install every stage. Each script below is independent;
the repository does not connect all seven into one Day 6 pipeline.

```mermaid
flowchart TD
    Q[Original question and conversation history] --> W[Optional query rewriting]
    W --> M[Optional query variants]
    M --> R[Retrieve candidates]
    R --> P[Optional child-to-parent expansion]
    P --> F[Deduplicate, optionally fuse and rerank]
    F --> C[Optional contextual compression]
    C --> B[Select and format context within budget]
    B --> G[Generate answer or structured extracts]
    G --> V[Validate sources, quotes and answer contract]
    V --> D{Checks pass?}
    D -->|Yes| A[Render the answer]
    D -->|No evidence or failed checks| N[Abstain or use an explicit recovery policy]
```

Deduplication can also happen before parent expansion to avoid repeated lookups;
after expansion, several children can still resolve to the same parent.
Compression and ranking order should be evaluated for the application rather
than assumed universally best. Budget **after** expansion and final formatting
so that the text actually sent to generation fits.

The following Python snippets are independent: each includes its own data and
can be pasted into a scratch Python file. They use plain functions and loops
first. The actual exercises use the `Document`, Runnable and Pydantic concepts
already introduced in previous days; those foundations are not repeated here.

## Lesson 1 — Query rewriting with preserved input

Script: [01_query_rewriting.py](01_query_rewriting.py).

### Technique, problem and input structure

Query rewriting turns the latest user question into a standalone search
formulation. In a conversation, “Where can I download them?” depends on the
earlier discussion. A retriever given only that sentence cannot tell whether
“them” means reports, invoices or attachments.

The input is a dictionary with two string values, like a PHP associative array:

```text
request: dict
  history:  "We are discussing CSV report exports in the sample app."
  question: "Where can I download them?"
```

`history` here is one plain context string, not a stored chat-message history
or automatic conversation memory. The application supplies it. The model can
use “CSV report exports” as the referent of “them”; it cannot recover context
that was never supplied. Missing or conflicting history should lead to an
explicit clarification policy in a real application, not invented details.

The output retains both inputs and adds a separate `search_query: str`. The
temporary structured model result is `SearchQuery(query: str)`, with a length
constraint of 1–240 characters; the pipeline stores its `.query` value.

### How the script executes

1. Build a prompt with `{history}` and `{question}` placeholders.
2. Ask local Ollama to rewrite the question, preserve its intent and constraints,
   and avoid answering it.
3. Parse and validate the generated JSON as a `SearchQuery` instance.
4. Extract `result.query`. The script uses a small lambda; an ordinary function
   returning that attribute would perform the same operation.
5. `RunnablePassthrough.assign` adds `search_query` to the returned dictionary,
   while retaining `history` and `question`. It does not add a key to the original
   input dictionary; this does not imply a deep copy of every nested object.
6. Print the original question, rewrite and unchanged-input check.

Illustrative output; generated wording can vary:

```text
{
  history: "We are discussing CSV report exports in the sample app.",
  question: "Where can I download them?",
  search_query: "sample app CSV report exports download"
}
```

Keep the fields separate for the same reason a backend keeps a user's search
text separate from a normalized SQL search parameter: they have different jobs.
`search_query` helps retrieval; the original `question` remains the user-facing
intent for answering and debugging. History may still be needed by the answer
stage to interpret that original question. Comparing both fields reveals drift.

**Rewriting is not retrieval.** This script returns no Documents and answers no
question. A later retriever would consume `search_query` and return evidence.

### Python bridge: adding a field without replacing the input

This deterministic example demonstrates dictionary handling only. It uses a
hard-coded rewrite; it does not imitate the model's inference:

```python
def attach_search_query(request, search_query):
    result = request.copy()
    result["search_query"] = search_query
    return result

request = {"question": "Where can I download them?"}
result = attach_search_query(request, "CSV report download location")
print(request)  # {'question': 'Where can I download them?'}
print(result["search_query"])  # CSV report download location
```

### Placement, optionality and production considerations

Place rewriting **before retrieval**, with access to relevant conversation
context. It is optional: clear standalone questions can be searched directly.
Introduce it when evaluation exposes conversational-reference failures. Measure
retrieval quality and intent preservation, not whether a rewrite sounds fluent.

The benefit is a more explicit retrieval request. Costs include an additional
generation call, latency, and possible loss or invention of constraints. Keep
the raw question for audit; scope and minimize conversation data in production.
The script's string field is a teaching input, not a production history manager.

**Execution split:** rewriting requires generative model inference. Prompt
formatting, schema validation, attribute access and dictionary assignment are
deterministic for the same data. Valid JSON does not prove a faithful rewrite.

**Exercise:** switch history to password resets and ask “Where do I get that
link?” Compare the rewrite with and without context.

**Assessment:** which field should retrieval use? Which user intent should the
answer satisfy? Does this script perform retrieval at all?

## Lesson 2 — Multi-query retrieval

Script: [02_multi_query.py](02_multi_query.py). Additional syntax practice:
[00_unpacking.py](00_unpacking.py).

### Technique, problem and data structures

Multi-query retrieval searches more than one formulation of a question. A
compound request about downloading reports **and** their expiry may have two
relevant passages. A single top-1 search might find only the expiry passage.
Complementary searches can find evidence for the other part.

The initial request contains `question: str`. Generated `QueryVariants` holds
exactly two strings. The pipeline then preserves these stages:

| Field | Type | Meaning |
| --- | --- | --- |
| `question` | `str` | Original user request |
| `queries` | `list[str]` | Original question plus cleaned, distinct variants; at most three |
| `rankings` | `list[list[Document]]` | One ranked result list for each query |
| `documents` | `list[Document]` | First-seen union of the retrieved IDs |

Before following the code, visualize the nested list. These are illustrative
hits consistent with the small corpus, not a guarantee for every model run:

```text
queries[0] = original download-and-expiry question
queries[1] = "report download location"
queries[2] = "report expiration policy"

rankings: list[list[Document]]
[
    [Document(id="retention", ...)],  <- rankings[0], results for queries[0]
    [Document(id="exports",   ...)],  <- rankings[1], results for queries[1]
    [Document(id="retention", ...)],  <- rankings[2], results for queries[2]
]
```

The outer list groups searches. Each inner list contains that search's ordered
Documents. At `k=2`, an inner list can have two Documents; it does not become a
flat list automatically. Batch results align with input query order even when
the calls are scheduled concurrently.

### How the script executes

1. Embed and index the three synthetic Documents. Create a top-1 retriever.
2. Ask Ollama for exactly two short complementary search queries.
3. Build `candidates` from the original question and both generated strings.
   `.strip()` removes surrounding whitespace from each generated query and
   `[:240]` bounds its length. The original string is retained as supplied.
4. Remove empty strings and duplicate query strings, keeping first occurrence.
   Return at most three queries. This is case-sensitive string deduplication,
   not semantic equivalence detection.
5. Call `retriever.batch(queries, config={"max_concurrency": 2})`: multiple
   inputs go through the same retriever, yielding the nested list above.
6. Loop over each inner list and each Document. Require a nonempty stable ID.
   Store the first Document encountered for each ID with `setdefault`.
7. Return those dictionary values as one list; retain all intermediate fields
   for inspection. Consecutive `assign` stages are necessary because each reads
   fields produced by the preceding stage.

The input question in the script is:

```text
Where can I download exported reports and when do they expire?
```

For the illustrated hits, the union is `[retention, exports]`. The repeat
`retention` is removed. Different variants or retrieval rankings may change it.

### Python bridge: loops first, then `*`

First write the operation as a loop. Then compare its unpacked equivalent:

```python
question = "Where can I download reports?"
variants = ["  CSV export location  ", "  report download screen  "]

queries = [question]
for query in variants:
    queries.append(query.strip())

cleaned = []
for query in variants:
    cleaned.append(query.strip())
unpacked = [question, *cleaned]

print(queries == unpacked)  # True
print([question, cleaned])  # The last item is a nested list.
print(unpacked)             # Three strings in one flat list.
```

In the script, `*(query.strip()[:240] for query in variants.queries)` unpacks
a generator expression. Python consumes its yielded strings into the outer
list. Here `*` means iterable unpacking, not multiplication.

`dict.fromkeys()` builds keys from an iterable. Duplicate keys occur once;
converting the dictionary back to a list gives its keys in insertion order:

```python
queries = ["CSV exports", "report expiry", "CSV exports"]
unique = list(dict.fromkeys(queries))
print(unique)  # ['CSV exports', 'report expiry']
```

The dictionary's values are `None` in this example; we need only its keys.
For a PHP comparison, it resembles indexing distinct string values as array
keys, then reading `array_keys`, while preserving encounter order.

`setdefault(key, value)` inserts only if the key does not already exist. This
small standalone nested-result example uses dictionaries instead of Documents
so you can focus on the operation:

```python
rankings = [
    [{"id": "retention", "text": "First copy"}],
    [{"id": "exports", "text": "Download reports"}],
    [{"id": "retention", "text": "Later copy"}],
]
unique = {}
for matches in rankings:
    for document in matches:
        document_id = document["id"]
        if document_id not in unique:
            unique[document_id] = document

# Equivalent shorter method for that conditional insertion:
first = {}
for matches in rankings:
    for document in matches:
        first.setdefault(document["id"], document)

print(list(first))                  # ['retention', 'exports']
print(first["retention"]["text"])    # First copy
print(first == unique)              # True
```

### Deduplication versus RRF fusion

Deduplication answers “which IDs appeared?” It discards repeated occurrences;
it does not combine rank evidence. RRF instead accumulates contributions from
rank positions across result lists and sorts by the resulting score, as in
Day 5. This script performs **no RRF**. `[retention, exports]` is first-seen
order, not proof that retention is more relevant. Identical text with different
IDs remains two Documents; conflicting versions with one ID silently keep the
first here, so stable identity/version handling matters in production.

### Placement, optionality and production considerations

Generate variants before retrieval; combine their results afterward, before
final selection/generation. This is optional. Introduce it when measured coverage
or recall improves enough to justify extra work. Compare against the original
query's hits, and measure irrelevant additions as well as missing evidence.

The benefit is broader wording/aspect coverage. Each variant adds embedding
and search work, plus query-generation latency; duplicate or drifting variants
can add no useful evidence or introduce noise. Top-1 makes the effect visible
for teaching, but is not a generally optimal production setting. Budget the
number of variants and evaluate fusion/reranking separately.

**Execution split:** variant generation and embedding computation use model
inference. Query cleanup, batching orchestration, vector scoring over supplied
vectors, ID deduplication and formatting are algorithmic. Model-produced
variants and observed semantic rankings may vary between runs.

**Exercise:** compare `k=1` and `k=2`; report which IDs are added by variants.
As a separate extension, compare the current union with Day 5 RRF.

**Assessment:** what does `rankings[1][0]` represent? Why does `setdefault`
retain the first Document? Why is deduplication not rank fusion?

## Lesson 3 — Contextual compression

Script: [03_contextual_compression.py](03_contextual_compression.py).

### Technique, problem and input structure

Contextual compression reduces retrieved content using the current question.
The goal is to send useful evidence, rather than every unrelated sentence, to
answer generation. A retrieved manual may discuss downloads, passwords and
billing even when the user asks only about downloads.

```text
request:
  question: "How can I download CSV reports?"
  documents: [
    Document(id="manual", source="manual.txt", text=download + password + billing sentences),
    Document(id="billing", source="billing.txt", text=billing sentence)
  ]
output: list[Document] containing copied Documents with retained sentences
```

`source` above abbreviates `document.metadata["source"]`, and `text` abbreviates
`page_content`. The output keeps a Document's ID/source, adds
`metadata["compression"] = "keyword_sentences"`, and changes only the returned
copy's content. Documents with no surviving sentences are omitted.

### How the script executes

1. Lowercase the question and use `re.findall(r"\w+", ...)` to extract words.
2. Convert words to a set and subtract the explicit `ignored` word set.
3. Split each retrieved Document at whitespace following `.`, `!` or `?`.
   This simple regex is not a general-purpose linguistic sentence splitter.
4. Keep a sentence when its word collection intersects the query-keyword set.
5. If any sentence remains, join it with spaces and call `model_copy(update=...)`
   with replacement text and copied/extended metadata. This is a Pydantic
   object-copy method; the word `model` here does not mean LLM inference.
6. Return the new list. Native `compress(request)` and its `RunnableLambda`
   wrapper execute the same deterministic function.

For the script's question, the retained text is:

```text
Download CSV reports from the exports screen.
```

The password/billing sentences disappear from the returned context. The
original Documents remain unchanged. With this fixture, content shrinks from
151 to 45 characters; those counts exclude any later prompt/citation formatting.

### Python bridge: set difference and intersection

Sets hold unique members; their printed iteration order should not be relied
on. We sort the demonstration output to make it predictable:

```python
question_words = {"how", "can", "i", "download", "csv", "reports"}
ignored = {"how", "can", "i"}
keywords = question_words - ignored
print(sorted(keywords))  # ['csv', 'download', 'reports']

sentence_words = {"download", "reports", "here"}
overlap = keywords.intersection(sentence_words)
print(sorted(overlap))  # ['download', 'reports']
print(bool(overlap))    # True: keep this sentence.
print(bool(keywords.intersection({"password", "reset"})))  # False
```

`A - B` means members of A absent from B; `A.intersection(B)` means members
present in both. Think of SQL `EXCEPT` and `INTERSECT` over word rows, rather
than subtraction of numeric scores.

Before reading the script's list comprehension, here is the filtering loop
with an ordinary function and tiny strings:

```python
def keep_sentences(sentences, keywords):
    kept = []
    for sentence in sentences:
        words = set(sentence.lower().split())
        if keywords.intersection(words):
            kept.append(sentence)
    return kept

sentences = ["Download CSV reports", "Reset your password"]
print(keep_sentences(sentences, {"csv"}))  # ['Download CSV reports']
```

This snippet omits punctuation handling for clarity; the exercise uses regex
tokenization. The script's comprehension is the same retain-if-overlap pattern.

### Placement, optionality and production considerations

Compress after retrieval, before final context budgeting and generation.
Discarding unrelated text can reduce prompt size and distraction. It can also
discard essential qualifiers, negation, headings or neighboring evidence.

Compression is optional and may be unnecessary when effective chunking already
returns compact, focused passages. Evaluate chunking/retrieval quality first;
add compression only when measured answer/evidence retention and latency/cost
justify it. It cannot recover evidence the retriever never returned.

This is **keyword-based extraction**, not semantic compression. A synonym such
as “obtain” may not match “download”; a shared word can retain an irrelevant
sentence. Semantic compression uses meaning-aware scoring or generation, often
with an embedding model, reranker or LLM. It needs its own evaluation and may
add inference cost; generative summaries can alter evidence. No such compressor
is implemented here. Preserve original source content for later quote checks.

**Execution split:** this script is fully deterministic and makes no model
calls, including no embedding calls. Copying Documents and adapting the function
to LCEL do not introduce inference.

**Exercise:** compare “How do I obtain exports?” with “CSV download”. Identify
the exact shared tokens before deciding whether the output is useful.

**Assessment:** why might better chunking make compression unnecessary? How
could removing one sentence destroy an otherwise correct answer's context?

## Lesson 4 — Parent-child retrieval

Script: [04_parent_child.py](04_parent_child.py).

### Start with the parent dictionary

A parent is a larger section, stored as a Document. Before any retrieval,
the script builds a `dict[str, Document]`:

```text
parents
  dictionary key "reports"
    -> Document.id = "reports"
       page_content = download sentence + report-expiry sentence
       metadata.source = "reports.txt"
  dictionary key "account"
    -> Document.id = "account"
       page_content = password-reset sentence + profile-name sentence
       metadata.source = "account.txt"
```

The dictionary key is the lookup address. `Document.id` is a field on the stored
object. The fixture deliberately makes them equal, but Python does not enforce
that relationship. The resolver uses the dictionary **key**. Treat equality
and consistent updates as an application invariant.

This resembles two related SQL tables:

| SQL analogy | Python representation | Example |
| --- | --- | --- |
| `parents.id` primary key | Parent dictionary key | `"reports"` |
| Parent row's identity field | Parent `Document.id` | `"reports"` |
| `children.id` primary key | Child `Document.id` | `"reports-1"` |
| `children.parent_id` foreign key | Child `metadata["parent_id"]` | `"reports"` |
| Source filename column | Parent/child `metadata["source"]` | `"reports.txt"` |

These Python objects are not SQL tables and have no database-enforced foreign
keys. A missing parent causes the resolver's dictionary indexing to raise
`KeyError`; that exposes a broken reference rather than inventing parent text.

### Technique, problem and child data

Small passages can make focused search targets while the answer needs the
surrounding section. The technique indexes smaller **children**, then expands
hits back to larger **parents** for generation.

```text
children: list[Document]
  reports-1 -> parent_id reports -> download sentence
  reports-2 -> parent_id reports -> expiry sentence
  account-1 -> parent_id account -> password sentence
  account-2 -> parent_id account -> profile sentence
```

Only child content receives embeddings in this script. Parent content lives
in the dictionary. This separates the search unit from the context unit.

### How the script executes

1. Build the two parent Documents and keyed dictionary above.
2. Iterate `for parent_id, parent in parents.items()`. Each iteration supplies
   one dictionary key and its Document value.
3. Split each parent on `". "`. `enumerate(..., 1)` assigns sentence numbers
   beginning at 1. Create child IDs and metadata linking each to its parent.
   This teaching split can remove a sentence's delimiter; it is not a robust
   production text splitter or an offset-preserving representation.
4. Embed/index the children, then retrieve the nearest two children for a query.
5. `resolve_parents` reads the child hits' `parent_id` values and deduplicates
   them in first-hit order using `dict.fromkeys`.
6. Look up each distinct parent key and return `list[Document]` of larger parents.
   A small lambda in the LCEL chain passes both hits and the parent dictionary
   to this ordinary function.

```mermaid
flowchart LR
    Q[Question string] --> S[Search child vector index]
    S --> C1[Child reports-1]
    S --> C2[Child reports-2]
    C1 --> K[Read parent_id: reports]
    C2 --> K
    K --> U[Deduplicate parent keys]
    U --> P[parents dictionary lookup]
    P --> O[One reports parent Document]
```

Illustrative input/output:

```text
query: "How do I download CSV reports and when do reports expire?"
child hits: [reports-1, reports-2]
parent IDs before deduplication: [reports, reports]
output: [Document(id="reports", content=download + expiry sentences)]
```

The script retrieves once to print child hits and again through the pipeline;
these are two searches for inspection. It does not pass that first `hits` list
into the second invocation.

### Python bridge: keys, values and foreign-key lookup

This plain dictionary example makes the lookup visible before the exercise's
Document objects and comprehensions:

```python
parents = {
    "reports": {"id": "reports", "text": "Download reports. Reports expire."},
    "account": {"id": "account", "text": "Reset passwords."},
}
child_hits = [
    {"id": "reports-1", "parent_id": "reports"},
    {"id": "reports-2", "parent_id": "reports"},
]
result = []
seen = set()
for child in child_hits:
    parent_id = child["parent_id"]
    if parent_id not in seen:
        result.append(parents[parent_id])
        seen.add(parent_id)
print(len(result))         # 1
print(result[0]["text"])   # Download reports. Reports expire.

for key, parent in parents.items():
    print(key, parent["id"])  # reports reports; then account account
```

In PHP this is an associative array lookup such as `$parents[$parentId]`.
SQL would join child foreign keys to parent primary keys, then remove duplicate
parents. `enumerate(sentences, 1)` is simply a loop with an incrementing counter;
it returns `(index, sentence)` pairs and does not create the relationship itself.

### Placement, optionality and production considerations

Child indexing happens during ingestion; parent expansion happens **after child
retrieval and before final context budgeting/generation**. It is optional. Add
it when evaluation shows that focused chunks retrieve well but omit surrounding
context needed for answers.

Benefits include focused matching and coherent larger context. Trade-offs are
more records, version/link maintenance, extra lookups and much larger returned
text. Two child hits can yield one parent; small child `k` does not bound parent
characters or tokens. Apply authorization to both indexed children and returned
parents; a matched excerpt must not expose an unauthorized larger section.
Production storage and splitting are design choices, not implemented services.

**Execution split:** splitting, ID creation, dictionaries and parent resolution
are deterministic. Child/document and query embeddings require model inference.
Similarity scoring then uses those vectors; there is no chat-model generation.

**Exercise:** search password reset and inspect child IDs versus parent IDs.
Temporarily remove the matching parent key to observe `KeyError`, then restore it.

**Assessment:** what exactly is embedded? Which value acts as the foreign key?
Why might parent expansion increase irrelevant text and require a later budget?

## Lesson 5 — Context budgeting and selection

Script: [05_context_selection.py](05_context_selection.py).

### Technique, problem and input structure

Context budgeting chooses how much retrieved text to send to generation. Even
relevant ranked or expanded Documents can exceed the available prompt space.
Selection here happens at Document granularity; it does not truncate passages.

```text
request:
  documents: ranked list[Document]
    exports       -> source exports.txt
    exports-copy  -> source exports.txt
    oversized     -> source long.txt
    retention     -> source retention.txt
  max_chars: 180

output:
  documents: selected list[Document]
  context: exact formatted str
  used_chars: len(context), int
```

Ranking is an input assumption. The selector neither scores nor reranks.
`metadata["source"]` must exist; IDs/source filenames are used as uniqueness
keys. A filename is a teaching identifier here, not a globally unique production
source key.

### How the script executes

1. Reject a negative budget with `ValueError`.
2. Walk Documents in their current order, keeping lists of selected Documents
   and formatted blocks, plus sets of already selected IDs and sources.
3. Skip a Document if its ID or source has already been **selected**.
4. Format a candidate block as `[id] source=filename`, newline, then content.
   Tentatively join it with accepted blocks using `"\n\n"` separators.
5. If the resulting character length exceeds the budget, skip this candidate
   and continue. A later smaller Document might fit. A skipped candidate's
   source is not marked seen.
6. Otherwise accept it and mark its ID and source seen. There is no backtracking.
7. Return the selected Documents, exact joined context and its length.

This is **greedy selection**: accept the next eligible item that fits. It is
simple and predictable but does not optimize relevance per token or globally
choose the best subset. The script also imposes one passage per source, an
independent diversity policy rather than a requirement of budgeting.

For the fixture, `exports-copy` loses to the already selected `exports` from
the same source, the oversized item is skipped, and `retention` still fits:

```text
Selected IDs: ['exports', 'retention']
Characters including labels: 141 / 180
Zero budget: []
```

### Python bridge: budget the rendered text, not just passages

```python
first = "[exports] source=exports.txt\nDownload CSV reports from the exports screen."
second = "[retention] source=retention.txt\nReports expire after seven days."
context = "\n\n".join([first, second])
print(len(first))    # 74: 29 header/newline + 45 passage characters
print(len(second))   # 65: 33 header/newline + 32 passage characters
print(len(context))  # 141: 74 + 2 separator characters + 65
print(len(context) <= 180)  # True
```

Labels, newlines and separators are part of the string the model receives;
they cannot be omitted from counting. Here `len(str)` counts Unicode code
points, not UTF-8 bytes, display width or model tokens. Tokenization splits
text differently across languages and models; a character count cannot reliably
stand in for a token count.

Plain loops show the greedy policy without Runnable syntax:

```python
sizes = [7, 6, 3]
remaining = 10
selected = []
for size in sizes:
    if size > remaining:
        continue
    selected.append(size)
    remaining -= size
print(selected)   # [7, 3]: skip 6, then try the later 3
print(remaining)  # 0
```

This snippet illustrates only the fit/continue rule; the exercise counts whole
formatted strings and enforces ID/source uniqueness too. Its
`candidate_blocks = [*blocks, block(document)]` means a new list with previous
blocks followed by the candidate, using the unpacking already explained above.

### Placement, optionality and production considerations

Place final budgeting **after parent expansion and any compression**, before
answer generation. Some input-capacity control is required for a bounded model;
this particular greedy character budget and one-per-source rule are optional
educational policies, not universal production algorithms.

Production token accounting must use the selected model's tokenizer/prompt
format, count the entire request (instructions, question, history, context and
other overhead), and reserve output capacity. Do not use a fixed characters-to-
tokens ratio as a guaranteed fit rule. Budget enforcement prevents overlong
requests; it does not decide whether enough evidence remains to answer.

The one-per-source policy can discard essential complementary passages from
the same manual. For example, a download passage and an expiry passage may
both be required but share one source. Evaluate answer/evidence coverage and
consider per-source limits or diversity-aware selection if justified. The
current script intentionally keeps its stricter rule.

**Execution split:** all operations in this script are deterministic and use no
model. Reranking before it or answer generation after it is separate work.

**Exercise:** lower `max_chars` and calculate which whole block fits. In a
separate experiment, put complementary facts in two passages from the same
source and observe which evidence the policy discards.

**Assessment:** why continue after an oversized item? What consumes context
besides passages? Is a character budget a model-token budget?

## Lesson 6 — Citation generation and verified rendering

Script: [06_citation_generation.py](06_citation_generation.py).

### Technique, problem and data structures

Citation generation attaches source references to an answer. A label alone
does not prove that its source contains the answer text. This lesson therefore
uses a **structured extractive answer**: the model selects quotes instead of
writing unchecked prose, and the application renders only validated extracts.

The request starts with `question: str`. Retrieval adds Documents, formatting
adds `context: str`, and generation adds a `CitedAnswer` instance:

```text
CitedAnswer
  citations: list[Citation], at most 3
    Citation
      source_id: one of "exports", "retention", "passwords"
      quote: nonempty str
```

The ID restriction describes the tiny fixed corpus, not necessarily this
request's retrieved context. Pydantic validates the shape/allowed IDs; it does
not look up Documents or check quotations.

### How the script executes

1. Embed/index three Documents, then retrieve two for the question.
2. Retain the question and retrieved Documents. Format each passage with its
   plain `source_id` for the model to reference.
3. Ask Ollama to select exact complete sentences answering the question, with
   an empty citation list when evidence is absent. Parse as `CitedAnswer`.
4. `render_verified` builds `by_id`, a dictionary of **retrieved** Documents.
5. If the citation list is empty, return `I do not know from these sources.`
6. For each citation, require a retrieved source with that ID, a non-whitespace
   quote, and exact substring containment in that source's `page_content`.
7. Reject the entire draft if any check fails. Otherwise deduplicate repeated
   `(source_id, quote)` pairs and render only those quotes plus labels/source map.

Illustrative input/output for a supported question:

```text
question: "How do I download CSV reports?"
retrieved IDs: [exports, retention]
draft: {citations: [{source_id: exports,
                    quote: "Download CSV reports from the exports screen."}]}
rendered:
Download CSV reports from the exports screen. [exports]
Sources: [exports] exports.txt
```

For the unsupported refund-fee question, the intended model output is
`citations=[]`, which produces abstention. The model may instead choose an
irrelevant real quote: existence checks alone cannot detect that mistake.

### Source existence and exact quote matching

A source ID can be valid in the corpus but absent from this request's retrieved
Documents. The application must check request-local evidence, not just the
schema's enum. This independent plain-Python example demonstrates the checks:

```python
def valid_citation(source_id, quote, sources):
    text = sources.get(source_id)
    if text is None:
        return False
    if not quote.strip():
        return False
    return quote in text

sources = {"exports": "Download CSV reports from the exports screen."}
print(valid_citation("exports", "Download CSV reports", sources))  # True
print(valid_citation("passwords", "Reset passwords", sources))    # False
print(valid_citation("exports", "The fee is 10", sources))         # False
```

Python `quote in text` checks literal, case-sensitive contiguous text. It is
not fuzzy matching; whitespace, case and punctuation changes can fail. The
prompt asks for complete sentences, but the validator checks **containment**,
not sentence completeness: a nonempty fragment can pass too. It does not
normalize text or infer meaning. A schema-invalid model response raises during
parsing before this renderer; it is not automatically converted to abstention.

### Placement, optionality and production considerations

Generate citations with the answer/extracts **after evidence selection**; check
them **before rendering to the caller**. Citations are optional for generic
RAG, but if the product promises source-backed answers, explicit provenance
checks should be part of that contract. This particular extract-only format
is one possible contract, not a requirement for all applications.

It provides inspectable provenance and avoids appending unchecked generated
prose. The trade-off is limited synthesis and strict formatting: real quotes
may still be false, irrelevant, incomplete or misleading out of context. Rejecting
a whole draft because one citation fails is conservative and can reduce answer
availability. Production recovery might retry within a budget or ask for better
evidence; neither behavior is implemented here. Use stable source/version IDs
and authorized retrieval scope, not only filenames or a fixed corpus enum.

**Execution split:** evidence/query embeddings and quote selection use model
inference. Context formatting, Pydantic parsing, source lookup, quote matching,
deduplication and rendering are deterministic. Passing them does not guarantee
factual correctness or eliminate hallucinations.

**Exercise:** change a generated quote's number or ID and call the renderer
again. Also test a real but irrelevant quote to identify the validator's limit.

**Assessment:** why must corpus IDs still be checked against retrieved context?
Does exact quote containment prove that a quote answers the question?

## Lesson 7 — Grounding validation failure paths

Script: [07_grounding_validation.py](07_grounding_validation.py).

### Technique, problem and data structures

Grounding validation checks whether answer claims are supported by supplied
evidence. A correct citation can accompany an incorrect claim: the source may
say “reports expire after seven days,” while the answer says “reports never
expire.” Source existence alone misses this contradiction.

Introduce the three distinct fields before following the validator:

| Concept | Field/object | Example |
| --- | --- | --- |
| Claim | `Claim.text` — what the answer asserts | `"Reports never expire."` |
| Source | Retrieved `Document` identified by `Claim.source_id` | `"retention"` |
| Supporting evidence | `Claim.quote` — text attributed to that source | `"Exported reports expire after seven days."` |

The label “supporting evidence” is a proposed relationship until checked. An
authentic quote can contradict, rather than support, the claim.

```text
request:
  claims: list[Claim(text: str, source_id: str, quote: str)]
  documents: list[Document]
output:
  accepted: bool
  errors: list[str]
  abstain: bool
```

All three Claim fields have minimum length 1. They have no schema-level source
membership, substring or entailment check. Those are application responsibilities.

### How the script executes

1. Build a dictionary of retrieved Documents keyed by `Document.id`.
2. Loop over claims using `enumerate(claims, 1)` to number error messages.
3. Require the cited source to exist in that dictionary.
4. Require a non-whitespace quote contained literally in the source text.
5. Require `claim.text == claim.quote`. This is an intentionally narrow
   **extractive contract**, not general semantic entailment.
6. Accept only a nonempty claim list with no errors. One failed claim rejects
   the draft. No claims means abstention, not accepted success.

The function uses `if`/`elif`: each claim receives only the first applicable
error, rather than every possible error. The example supplies five deterministic
cases rather than asking an LLM to produce failures on demand:

| Case | Output |
| --- | --- |
| Exact quote used as claim, retrieved source exists | `accepted=True, errors=[], abstain=False` |
| Invented source | `accepted=False`, unknown-source error, `abstain=True` |
| Quote absent from actual source | `accepted=False`, quote-absent error, `abstain=True` |
| Real quote with different/unsupported claim | `accepted=False`, exact-claim error, `abstain=True` |
| Empty claims list | `accepted=False, errors=[], abstain=True` |

The unsupported-claim case does not trigger a semantic contradiction detector.
It fails because the strings differ. A truthful paraphrase would fail too.

### SQL bridge: three separate checks

These are **conceptual analogies**, not SQL run by this script:

| Responsibility | SQL analogy | Python check |
| --- | --- | --- |
| Source existence | `EXISTS (SELECT 1 FROM retrieved_sources WHERE id = :source_id)` | `by_id.get(claim.source_id)` is not `None` |
| Quote containment | `page_content LIKE '%quote%'` | `claim.quote in document.page_content` |
| Extractive claim equality | `claim_text = quote_text` | `claim.text == claim.quote` |

For actual SQL, use parameters, escape literal `%`/`_` when using `LIKE`, and
choose case/collation rules explicitly; SQL `LIKE` is not identical to Python
literal substring membership. Likewise, SQL equality can depend on collation.
The analogy separates foreign-key existence, content membership and equality.

Standalone Python shows a valid paraphrase being rejected by exact equality:

```python
source = "Exported reports expire after seven days."
quote = "Exported reports expire after seven days."
claim = "Exported reports have a seven-day expiry."

print(quote in source)  # True: authentic evidence text.
print(claim == quote)   # False: not the exact same string.
```

No linguistic judgment ran here. A correct paraphrase can differ in word order,
synonyms or expression while retaining meaning. Exact textual validation
intentionally rejects it under this contract; it cannot establish whether a
different string is true, false, entailed, or merely related.

### Citation validation versus grounding validation

| Check | Citation renderer in Lesson 6 | Validator in this lesson |
| --- | --- | --- |
| Source exists in request's context | Yes | Yes |
| Quote occurs literally in source | Yes | Yes |
| Separate generated claim compared with evidence | No separate claim field; only quotes are rendered | Yes, by exact equality |
| Semantic entailment of a paraphrase | No | No |
| Source truth or question relevance | Not established | Not established |

Lesson 6 reduces the problem by rendering only verified extracts. This lesson
makes an explicit claim field visible so you can test the extra relationship.
Neither implementation validates arbitrary free-form answers semantically.

### Placement, optionality and production considerations

Place the check **after generation and before accepting/displaying an answer**.
Evidence/claim validation is appropriate when the product commits to grounded
answers; this exact-equality implementation is optional and suitable only when
extraction is the intended contract. Do not impose it on paraphrase generation
and then interpret rejected paraphrases as necessarily false.

Its benefits are low latency, reproducible failures and transparent error
messages. Limitations include false rejection of valid paraphrases and acceptance
of irrelevant, untrue or context-stripped extracts. Passing this validator is
not a factual-correctness guarantee.

A potential future alternative is **semantic entailment**: assess whether the
evidence supports, contradicts, or is insufficient for the claim, using a suitable
inference model or evaluated judge. That adds model cost, uncertainty and
calibration needs. Evaluate labeled supported/unsupported claims, including
numbers, negation and paraphrases, before adopting it; retain source checks
and explicit abstention/review policy. It is not implemented by this exercise.

**Execution split:** this entire script is deterministic, with no model calls.
`RunnableLambda` adapts the function; Pydantic constructs/validates Claim shapes.
An upstream generator or future entailment evaluator would require inference.

**Exercise:** mix a valid and invalid claim; predict whole-draft rejection.
Then submit a valid paraphrase and explain its failure under the current contract.

**Assessment:** why is a true quote insufficient for a separate claim? Which
checks are schema validation and which run after parsing? What would semantic
entailment add, and what would it still not establish?

## Comparison matrix — responsibilities and placement

All seven techniques can be useful; none is a license to add complexity without
measuring its value. Keep a simple baseline and compare evidence coverage,
answer quality, failure behavior, latency and resource use. Lesson 8 supplies a
small retrieval-metric starting point, not a full evaluation of these stages.

| Technique | Responsibility | Recommended pipeline placement | Mandatory or optional? | Main limitations/trade-offs | Inference in this exercise |
| --- | --- | --- | --- | --- | --- |
| Query rewriting | Resolve conversational references into a standalone search query; preserve original intent separately | Before retrieval, with relevant history | Optional; add when evaluated conversational searches need it | Extra generation latency; drift; missing history cannot be reconstructed reliably | Chat generation for rewrite |
| Multi-query retrieval | Improve wording/aspect coverage and gather candidate lists | Generate variants before retrieval; deduplicate/fuse results afterward | Optional; require measured coverage gain versus cost/noise | More searches/embeddings; redundant variants; union is not a fused ranking | Chat variants plus corpus/query embeddings |
| Contextual compression | Remove unrelated content within retrieved candidates | After retrieval/expansion; before final budgeting/generation | Optional; often unnecessary with effective chunks | Keyword misses; lost qualifiers; no recovery of missing evidence | None; keyword extraction only |
| Parent-child retrieval | Match small children but return larger linked context | Child indexing at ingestion; parent resolution after retrieval | Optional; evaluate context completeness and overhead | Broken links/versioning, added text and scope checks, duplicate parents | Child/query embeddings, no chat generation |
| Context budgeting | Keep selected, formatted context within available capacity | After expansion/compression, before generation | Capacity control is needed; this greedy character/source policy is optional | Characters differ from tokens; greedy choices and source cap can omit key evidence | None |
| Citation generation | Produce source-linked extracts and validate provenance before rendering | Generate after retrieval/context selection; validate before display | Optional generally; enforce checks if promising verified provenance | Authentic quotes may be irrelevant/false/incomplete; strict matching reduces availability | Embeddings and quote-selection chat; checks deterministic |
| Grounding validation | Check claims against evidence under an explicit answer contract | After generation, before acceptance/display | Contract-dependent; exact equality only for extractive answers | No semantic entailment; rejects valid paraphrases; does not establish truth | None; supplied claims are fixtures |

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

The following observations are retained from earlier mentor runs, not a new
model benchmark performed for this documentation update. Generated wording and
semantic rankings may vary.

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
- [Python dictionaries: insertion order, fromkeys and setdefault](https://docs.python.org/3.14/library/stdtypes.html#mapping-types-dict)
- [Python sets: difference and intersection](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [Python iterable unpacking](https://docs.python.org/3.14/reference/expressions.html#list-displays)
- [rank-bm25 implementation](https://github.com/dorianbrown/rank_bm25)

Once each lesson is understood, work through its exercise and discuss its
assessment questions. The [Day 7 materials](../../03-agents/day-07/README.md)
are prepared separately; preparation does not mark learner completion.
