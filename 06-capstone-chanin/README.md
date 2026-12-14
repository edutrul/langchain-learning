# CHANIN • Find and review constitutional sources

A user asks for case law on disability pensions. A search may also find decisions
about pension amounts. How can you show which page matched, keep a nearby
result out of the answer and let a reviewer inspect the original after a restart?

Build up from a ranked list to a durable graph. This lab finds passages in
public Peruvian amparo and habeas corpus sources. Its answer is a list of
topic labels with literal citations. It cannot evaluate a person's claim,
certify current law, determine binding precedent or file anything. Use public
topic words only. The CLI saves the question and evidence in plaintext.

If you already know the Spanish wording, jump to
[literal TC lookup and review](#8-locate-an-exact-phrase-and-review-it).

## 1. Inspect the retrieval competition

Run from the repository root with the existing virtual environment. No package
installation or network is needed for the default examples.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/01_search.py
rtk proxy .venv/bin/python 06-capstone-chanin/02_support.py
```

The first example printed these ranks (passage lines omitted).

```text
05996-2025-PA/TC BM25 1 cosine 1 RRF 0.032787
05943-2025-PA/TC BM25 2 cosine 2 RRF 0.032258
06034-2025-PHC/TC BM25 None cosine 3 RRF 0.015873
```

Open [page 2 of the first result](https://www.tc.gob.pe/jurisprudencia/2026/05996-2025-AA.pdf#page=2)
and compare it with [page 3 of the second](https://www.tc.gob.pe/jurisprudencia/2026/05943-2025-AA.pdf#page=3).
The first contains «una pensión de invalidez». The second contains
«la suma específica de la pensión». These are fragments. Read surrounding
paragraphs, the disposition and any separate opinions before interpreting them.

In [retrieval.py](retrieval.py), set a breakpoint on `ranked = pipeline.invoke(query)`.
Step into `fuse`. Native Python would call `lexical(query)` and `semantic(query)`
then pass their dictionaries to `fuse`. LCEL fans out the same string through
`RunnableParallel` and passes both score maps to `RunnableLambda(fuse)`.
Each branch contributes its first five IDs at most once. For the winner,
1/(60+1) + 1/(60+1) = 0.032787. A missing rank contributes zero. Inspect
`ranking` for raw scores and branch ranks. A high score alone cannot approve a citation.

The second example changes only the claimed topic. Observed checks changed
from `exists=True, quote=True, support=True` to `True, True, False`.
The citation still exists and the characters still match. The reviewed topic
mapping rejects the new pairing. This measures support for a **passage lookup**
only. Broader legal inferences have no output field and must be declined.

## 2. Run, stop, inspect and resume

Each command starts a new process. Use fresh thread IDs when repeating a start.
These examples run offline. Inspect the PDF and the candidate before deciding.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start pension-1 "Find case law on disability pension"
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py inspect pension-1
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py resume pension-1 approve
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py inspect pension-1
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start hc-1 "Both for imminent threat"
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py resume hc-1 reject
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start vague-1 "Amparo?"
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start gap-1 "Case law on filing fees"
```

Observed in the pension demo, shortened to the decision fields

```text
route = jurisprudence    attempts = 1    status = pending    next = ["review"]
source_id = 05996-2025-PA/TC    topic = disability pension
after approve    status = approved    next = []
```

Only approval copies the draft into `answer`. A rejection leaves `answer={}`.
Drafts and rejected evidence remain visible for debugging. An approval records a
lab decision, with no legal authority or external effect. The reviewer should
check identity, page, scope, version, omitted context and relevance. Reject
when uncertain. Clarification ends that thread. Start a new one with a clearer question.

The SQLite file is `.local/langgraph/chanin.sqlite`. To isolate an experiment
put `--db .local/langgraph/experiment.sqlite` **before** the subcommand on
every invocation. The ID selects a checkpoint history inside that file.
`Command(resume=...)` supplies the return value of `interrupt()` when the
review node restarts. Earlier retrieval and generation have already finished.
No model or SPIJ connection is needed for this resume. This single-user CLI
supports review pauses, with no concurrent writer control, authentication,
encrypted storage or general crash-recovery command.

### Supported question shapes

Use `Find case law on <topic>`, `Jurisprudence for <topic>`, `Both for <topic>`,
`Find legislation and jurisprudence on <topic>` or `Law on amparo` /
`Law on habeas corpus`. The combined route adds the corresponding constitutional
label. It makes no claim that the case applies that provision. The original
question stays separate from the search string.

| TC collection | Topic words for the CLI |
| --- | --- |
| Amparo | disability pension, pension amount, occupational diseases, direct connection |
| Habeas corpus | sentencing, suspended sentence, connected rights |
| [TC typology decision](https://www.tc.gob.pe/jurisprudencia/2004/02663-2003-HC.pdf), PDF pages 4–7 | arbitrary detention, movement obstacles, imminent threat, prison conditions, judicial delay, missing detainee, recurrence |

The seven Spanish labels in [workflow.py](workflow.py) also work as topics.
For example, `preventivo` and `imminent threat` select the same lookup.
These English hints are authored search metadata. They carry no legal authority.
The narrow grammar intentionally rejects open-ended advice. A missing match
says nothing about the existence of other jurisprudence.

## 3. Trace the graph

```text
START -> classify -> clarify / unsupported --------------------> END
             |-----> law -------+   (both goes law -> cases)
             |-----> cases -----+-> validate -- missing/changed -> END
                                      |
                                      v
                                  generate <---- retry once
                                      |              |
                                      v              |
                                   verify -----------+-- exhausted -> END
                                      |
                                      v
                           review [interrupt + SQLite]
                                      |
                             approve / reject -> END
```

Model disagreement and tool errors also terminate with abstention. The two
branches run sequentially for a combined request so you can inspect the first
result and fail closed before continuing. The graph owns routing, limits and
tool arguments. A model has no tool permissions.

Every node receives a `State` TypedDict and returns a partial dictionary.
LangGraph merges changes by key. JSON-compatible values cross checkpoints.

| Node | Reads | Writes |
| --- | --- | --- |
| classify | question, mode (str) | Pydantic Intent as dict with route and topic, attempts (int), evidence (list), status (str) |
| clarify, unsupported | intent (dict) | status, reason (str) |
| law | intent, server (str) | evidence (list of source dictionaries) or abstention |
| cases | intent, mode, evidence | ranking (list of top three score records), updated evidence |
| validate | intent, evidence, server, status | validated status or abstention and reason |
| generate | question, mode, evidence, attempts, previous reason | Pydantic Answer as draft (dict), incremented attempts, reason |
| verify | intent, evidence, draft, attempts | checks (dict of bool), status and reason |
| review | draft, evidence, resumed decision (str) | status and answer (dict) |

Each source carries an ID, topic, kind, location, URL, collector, retrieval time,
exact extracted passage, quote and retrieval metadata. TC records include a
decision date and PDF SHA-256. The suffix on a typology ID distinguishes
passages within one decision. The official case number is in the location.
Legislation retains amendment notes and unknown version status. SPIJ comparison
tolerates whitespace changes only. Quote checks use the unchanged raw text.
Source material is untrusted. Mismatched records stop before the model, prompt
data is separated from system instructions, and extra answer fields are forbidden.
The local catalogue is a trust boundary. Review edits before running the lab.

Set breakpoints in `classify`, `jurisprudence`, `validate`, `verify` and
`review`. Generation gets two attempts total, including schema failures.
It sees the prior failure reason. A malformed source cannot be repaired by
generating another answer.

## 4. Compare local inference and live SPIJ

Default mode uses scripted Pydantic decisions, public snapshots and cached real
Nomic vectors. No inference occurs. `--mode ollama` uses local Qwen3 8B for
structured classification and extractive answer generation, plus a fresh
Nomic query embedding. Document vectors remain local. A deterministic scope
check vetoes model disagreement. `--spij` independently enables a real network
call regardless of model choice. Omit it for snapshots.

```bash
rtk ollama list
rtk proxy .venv/bin/python 06-capstone-chanin/01_search.py --query "pensión de invalidez"
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start local-1 "Find case law on disability pension" --mode ollama
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start live-1 "Both for preventivo" --mode ollama --spij ../spij-mcp/dist/server.js
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py start live-2 "Find legislation and jurisprudence on disability pension" --mode ollama --spij ../spij-mcp/dist/server.js
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py inspect live-2
```

Free-text exploration in 01 uses the raw query without the topic dictionary
and returns candidates only. In the observed Spanish search, the top hit was
05996-2025-PA/TC. All three Qwen3 CLI examples reached pending review in one
generation attempt. Output, scores and timings can vary. During development
Gemma 3 4B selected only jurisprudence on a combined request and the graph
abstained. Qwen3 is the tested default. No hosted inference is configured.

[spij.py](spij.py) expects Node and a trusted, already-built local SPIJ MCP
stdio server. A server path executes code. Never accept it from a question.
Live discovery returned `search_spij_norms(query, desde?, hasta?, orden?)`,
`get_norm_detail(id)` and `get_norm_article(id: string, articulo: number,
inciso?: number)`. Only the last tool is called after checking its schema.
The SPIJ IDx catalogue confirmed H682678. The adapter fixes article 200 and
selects item 1 or 2. It checks found, source, identifier and numbers before
comparing with the [SPIJ snapshot](https://spij.minjus.gob.pe/spij-ext-web/#/detallenorma/H682678).
Only these identifiers reach the server. The separate CHANIN connector supplied
the snapshot via get_legal_provision. SPIJ IDx and CHANIN have different
contracts from this Node server. No silent fallback occurs on failures.

## 5. Inspect and extend the jurisprudence corpus

The [TC publication index](https://www.tc.gob.pe/resolucion/publicadas-en-el-dia/)
provides direct AA and HC PDF links. The [TC search portal](https://ia.tc.gob.pe/jurisprudencia)
is another discovery source. This sample covers eight decisions and 14 curated
passages, with four amparo and four habeas corpus decisions. It is a convenience
sample. The seven typology excerpts were collected via CHANIN's
search_tc_jurisprudence and independently matched to PDF text. Seven additional
decisions came from official links in a partially downloaded publication index.
The acquisition run found 411 distinct eligible links in that partial file.
That count is neither a total nor a coverage estimate.

Optional ETL uses curl and Poppler pdftotext. The catalogue command downloads
missing public PDFs and checks the local cache. The limit command samples the
changing daily index. The find command runs local BM25 across staged pages.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/etl.py --catalogue
rtk proxy .venv/bin/python 06-capstone-chanin/etl.py --find "pensión de invalidez"
rtk proxy .venv/bin/python 06-capstone-chanin/etl.py --limit 4
```

1. Extract only official URLs matching the allowed pattern. Limit downloads to
   1–20 per index run. A saved file can be supplied via `--index PATH`.
2. Check PDF magic and first-page identity, collapse whitespace by page, retain
   the PDF hash, page numbers, URL and acquisition time. Failed OCR or mismatched
   identity calls for manual inspection. Full pages may contain personal data.
   They stay in ignored `.local/langgraph/tc/`. Keep those files local.
3. The observed cache contained 52 pages. All 14 selected passages matched.
   Cached checks compare stored hashes and page text. To recheck original bytes
   use a fresh cache. The lab does not authenticate a modified local cache.
4. Manually inspect each candidate in the original PDF. Record only short,
   non-personal excerpts with verified identifiers, location, date, hash and
   literal quote in [sources.json](sources.json). Review the role of each passage.
   A party's allegation, dissent or OCR artifact can mislead. No staged page
   enters an answer automatically.
5. Give each new topic a unique key, add a bilingual hint to `HINTS`, add a
   labeled evaluation case and rebuild the index locally with
   `rtk proxy .venv/bin/python 06-capstone-chanin/retrieval.py`.
   This replaces [vectors.npz](vectors.npz) using nomic-embed-text:v1.5.
   A fingerprint checks model tag, document strings and expanded queries.

## 6. Search across complete decisions

The complete daily HTML subsequently downloaded successfully. After removing
duplicate links it contained 247 AA and 164 HC PDFs. The fixed sample includes
the first 20 of each family plus the earlier typology decision. All 41 passed
the identifier check and yielded 273 pages. Topic-based drafts from `start`
use the 14 curated excerpts from section 5. The separate `locate` command
in section 8 can verify a literal phrase across the pinned sample.

The earlier examples answer a small set of reviewed lookups. This experiment
asks a different question. If you only know a few Spanish words, which pages
should you open first? Start with the public PDFs in
[the sample manifest](tc-sample-v1.json). Full text and the page index stay
in the ignored local cache. On this machine the sample is already staged.

From a clean checkout, run these two preparation steps. The first needs
network access to the TC for missing documents. The second sends page text
to the installed local Nomic model. Neither step runs during normal tests.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/etl.py --sample
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py index-pages
```

Now compare two families. These exact query strings have cached vectors.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "denegación de pensión por invalidez" --family AA
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "paradero de un detenido desaparecido" --family HC
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py evaluate-pages
```

Omit the filter to rank both families together. The default method is RRF.
A new phrase triggers local Ollama query embedding for RRF or cosine.
BM25 works offline on staged pages even before building the vector index.
Every result includes the original PDF link with a
page anchor. Inspect the surrounding argument before choosing any passage.
Search scores alone cannot admit a passage into either kind of answer.

Set a breakpoint in [pages.py](pages.py) at `selected`. The row positions
keep the filtered matrix aligned with page IDs. Each row represents one PDF
page. BM25 removes common Spanish words. Cosine compares the unexpanded
question with each page. The same RRF function used for the curated passages
merges the top five of each list. These are page ranks, so a decision can
appear more than once. The reader needs to check whether the relevant text
spans a page boundary.

To explore later documents from the [daily TC index](https://www.tc.gob.pe/resolucion/publicadas-en-el-dia/),
use `etl.py --family AA --offset 20 --limit 4` or substitute HC. The offset
applies after deduplication and filtering. A live list may change between
batches. Use the same saved HTML with `--index PATH` to hold order fixed.
Rebuild with `cli.py index-pages` after staging changes. A fingerprint binds
the matrix to page content, metadata, model tag and query set. Additional
decisions change ranks and evaluation results.

### Reading the page benchmark

[Eleven Spanish queries](page-queries-v1.json) each point to one known page.
These are authored probes derived from the reviewed material. Search receives
the query alone without a topic hint, target ID or family. A different page
may be equally relevant. Compare **known-page hits**, not legal accuracy.
Rank zero means the target missed the top five. For MRR@5, a hit at rank 2
contributes 1/2, a miss contributes 0, and we divide the sum by 11.

Observed on the pinned 273 pages, without a family filter

| Method | First hit at rank 1 | Target in top 5 | MRR@5 |
| --- | ---: | ---: | ---: |
| BM25 | 5/11 | 9/11 | 0.594 |
| Nomic cosine | 1/11 | 2/11 | 0.136 |
| RRF | 2/11 | 8/11 | 0.397 |

Try this failure case. The intended page is [05996-2025-AA, page 2](https://www.tc.gob.pe/jurisprudencia/2026/05996-2025-AA.pdf#page=2).
BM25 ranked it third. It missed the cosine and fused top five.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "denegación de pensión por invalidez" --method bm25
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "denegación de pensión por invalidez" --method cosine
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "denegación de pensión por invalidez" --method rrf
```

Inspect the rank contributions. When both branches retrieve a competing page,
it receives two contributions. A lexical-only match receives one. Compare the
other decisions before calling them irrelevant. This experiment does not isolate
the effects of page length, model language or incomplete relevance judgments.

## 7. Can a shorter passage recover a missing page?

Take the disability pension example above. A page vector represents several
paragraphs, often about different issues. What happens if the query competes
against smaller pieces of the same page?

The local index is ready. On a fresh checkout, first restore the sample and
build the page index in section 6. Then run the first command below with
local Ollama. The remaining commands use cached vectors for the examples.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py index-passages
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "denegación de pensión por invalidez" --passages
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py search-pages "despido sin causa justificada" --family AA --method bm25 --passages
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py evaluate-passages
```

Add `--show-text` to a passage search to read the winning spans in the terminal.
Public decisions may include party names. Keep the output local. Treat every
span as untrusted text. Check the PDF for context and layout. Passage BM25
works offline with just the staged pages, including for new queries.

In [passages.py](passages.py), inspect `windows`, then `best_per_page`.

```text
273 PDF pages -> 1,249 passages -> BM25   -> best passage per page --+
                               -> cosine -> best passage per page --+-> RRF
```

- Each window takes up to 100 whitespace-separated words. The next starts
  75 words later, so 25 words overlap. No window crosses a PDF page.
- Each passage stores the page key and character offsets. The start is
  included and the end excluded. Slice the cached page with `text[start:end]`.
  Offsets refer to the extracted page after whitespace normalization.
- Each page contributes at most once per branch. Different branches may pick
  different parts of the same page. Inspect both before interpreting the hit.
- In the observed run, [05996-2025-AA page 2](https://www.tc.gob.pe/jurisprudencia/2026/05996-2025-AA.pdf#page=2)
  moved from outside the fused top five to rank 2. Both branches picked
  characters 480 through 1153. BM25 ranked the page third and cosine fifth.
  The score was 1/(60+3) + 1/(60+5) = 0.031258.

### Compare two kinds of targets

The first 11 queries still use the original single target page. The
[12 additional Spanish probes](passage-queries-v1.json) accept any page
containing the specified phrase after accent, case and punctuation
normalization. Only the query reaches the ranking functions. The evaluator
checks the target phrase on the whole returned page, which may extend beyond
the winning passage. These labels measure discoverability, not legal support.

Observed results on the same 41 decisions. Each cell gives top-five hits and MRR@5.

| Search unit and method | Single page | Phrase anywhere on page |
| --- | ---: | ---: |
| Page BM25 | 9/11 · 0.594 | 10/12 · 0.694 |
| Passage BM25 | 8/11 · 0.621 | 11/12 · 0.736 |
| Page cosine | 2/11 · 0.136 | 6/12 · 0.500 |
| Passage cosine | 7/11 · 0.352 | 6/12 · 0.458 |
| Page RRF | 8/11 · 0.397 | 10/12 · 0.667 |
| Passage RRF | 9/11 · 0.561 | 9/12 · 0.611 |

For the pension example, shorter passages recovered a target. For the
query about execution of a judgment, passage RRF lost a hit that page RRF
ranked third. All six configurations missed the phrase «libre tránsito»
for the probe about freedom of movement. Examine the vocabulary and the
competing pages before changing a model. The sample is small and authored,
so neither configuration is a general winner.

**Exercise.** Trace the ranks for one recovered target and one lost target.
Would you choose the same method if a reviewer could read only one page
instead of five? Explain why top-five hits and reciprocal rank can move
in opposite directions.

## 8. Locate an exact phrase and review it

The paraphrase about freedom of movement missed its targets in section 7.
Suppose a reviewer already knows the words «libre tránsito». Can we show
exactly where that text occurs without asking a model to interpret it?

Run these commands from the repository root. The first verifies the sample
and downloads any missing PDFs. After staging, lookup and review run offline.
Use only public phrases. Avoid party names and personal details.

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/etl.py --sample
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py locate literal-1 "libre tránsito" --family HC
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py inspect literal-1
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py resume literal-1 reject
rtk proxy .venv/bin/python 06-capstone-chanin/cli.py evaluate-locations
```

For an approval exercise start a fresh thread, inspect it and choose
`resume THREAD approve` only after checking the original PDF. Use `--family AA`
for amparo. Omitting the filter searches both families.

```text
START -> locate -> validate -> generate -> verify -> review (pause)
            |          |                     |          |
        scan pages  recheck hits        retry limit     +-> reject
                                                        +-> approve -> recheck -> release or abstain
```

The explicit command supplies the intent. There is no model classification,
embedding or inference. [locator.py](locator.py) receives the literal string
in `question` and the family in `lookup`. It escapes regex characters and
checks word boundaries. Accents, case and spaces must match the extracted
page text. The phrase is limited to 3–120 printable characters including a
letter. Missing files and altered records fail closed.

Observed in the HC example

| PDF page | First matching character range, end excluded |
| --- | --- |
| [1](https://www.tc.gob.pe/jurisprudencia/2026/05014-2025-HC.pdf#page=1) | 1893–1907 |
| [3](https://www.tc.gob.pe/jurisprudencia/2026/05014-2025-HC.pdf#page=3) | 2301–2315 |
| [4](https://www.tc.gob.pe/jurisprudencia/2026/05014-2025-HC.pdf#page=4) | 1703–1717 |

The graph stores the first match on every matching page in `ranking`, in
manifest then numeric page order. It selects the first hit per decision for
up to two decisions. Here the draft had just one citation. The key
`05014-2025-HC#1` uses the PDF filename and page. The header identifier
is stored separately in `location`. The evidence includes the header date,
acquisition timestamp, page offsets, exact phrase, original URL, PDF hash and
extracted-text hash. The full surrounding page stays out of the checkpoint.

This verifies occurrence only. A mention could come from a party's submission.
Open the page and check the speaker and context. The graph cannot infer the
holding or legal applicability. On approval, it rechecks the pinned text and
citations after the interrupt. A modified or missing source prevents release.
Rejection requires no source access. The manifest is the trust boundary. A
different PDF extractor version may change the text hash even when the PDF
hash matches. Investigate that difference before updating a manifest.

The [15-case regression set](locations-v1.json) matched all 15 expected
page counts, all 12 draft ID lists and literal quote checks, 12 review pauses
and three required abstentions. No evaluation case auto-approves a result.

**Exercise.** Compare «Declaración testimonial» and «declaración testimonial»
with separate thread IDs. Why can the normalized phrase benchmark find the
same target for both while literal lookup returns different results?

## 9. Evaluate and investigate failures

```bash
rtk proxy .venv/bin/python 06-capstone-chanin/evaluate.py
rtk proxy .venv/bin/python -m unittest discover -s tests -p test_chanin_capstone.py -v
rtk proxy .venv/bin/python -m unittest discover -s tests -q
```

Observed offline results on [evaluation-v1.json](evaluation-v1.json)

| Measure | Result |
| --- | --- |
| Route / terminal or pending status | 23/23 each |
| Expected TC passage at rank 1 / in top 3 | 14/14 each |
| Complete evidence ID list | 15/15 |
| Draft citation IDs / literal quotes / topic support | 15/15 each |
| Required abstentions | 6/6 |

Two clarification cases are separate from abstentions. Timeout, fabricated ID
and wrong-topic faults are injected in memory. No evaluation automatically
approves a draft. These checks reuse the topic dictionary and catalogue,
including authored Spanish hints. They measure deterministic regression on a
closed set. They cannot estimate general search quality, legal correctness or
model accuracy. A useful next benchmark would include independently annotated
unseen queries and several relevant pages per question.

[cli.py](cli.py) wraps each start or resume in a local LangSmith SDK trace.
A summary goes to stderr with run ID, mode, status, attempts and milliseconds.
The run lives in memory. Raw nested tracing stays disabled. SQLite holds
timestamped checkpoint history, viewable in JSON on stdout. No hosted project,
ingestion, dashboard or online evaluation is used.

## Independent practice

1. Before running 01, predict the effect of removing the lexical contribution
   from the winner. Check the calculation in the debugger.
2. Search the staged pages for a pension phrase. Compare the first two PDFs.
   Explain why a passage outside the curated set cannot be cited automatically.
3. Add a test where a combined draft contains only one valid citation. Predict
   the three checks and total attempts before running it.
4. Start two threads and reject one after a restart. Prove that the other
   draft and its original question are unchanged.
5. Choose two pages returned for the disability pension query. Identify who is
   speaking in each passage. Would both count as relevant under your rubric?
   Write down the rubric before measuring again.

**Understanding check**

- Why does a correct source ID plus a literal quote leave support undecided?
- Which state fields let you distinguish a failed retrieval from a bad draft?
- Why must code before interrupt be safe to run twice?
- What does a perfect score on these authored searches leave unmeasured?

Pause here for learner review. Preparation and verification do not advance
the learning record.

### Framework references

[LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts),
[persistence](https://docs.langchain.com/oss/python/langgraph/persistence),
[ChatOllama](https://docs.langchain.com/oss/python/integrations/chat/ollama),
[MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) and
[LangSmith instrumentation](https://docs.langchain.com/langsmith/annotate-code).
Use the repository's pinned versions. The MCP client matches the installed
2.3.0 API used on Day 9.
