# Learning progress

## Day 15 transition — learner request on 2026-12-14

- At the learner's request, added a visual architecture guide under Day 15's
  `visual-guide/` and published an owner-private Site. Browser-verified desktop
  and 390px mobile layouts, rejection/abstention, task result reuse, release policy
  changes and delayed quality coverage. Animations are authored explanations,
  not new application executions or evidence of learner mastery.

- Learner explicitly states that the individual LangChain, LangGraph and
  LangSmith exercises are completed and requests the complete Day 15 architecture
  mini capstone. This records learner confirmation, not independent verification
  of every earlier exercise. Older detailed preparation notes below are historical.
- Day 15 integrates the synthetic Alpha/Beta application in a separate
  `05-langsmith/day-15` package. Prior exercises and private `.env` are preserved.
- Study order, explanations, exercises and assessment questions are in the
  Day 15 README. Day 15 understanding/completion remains pending.
- Mentor verification: 33 Day 15 tests plus all 84 existing tests passed. The
  application, local SDK comparison, baseline/rejected release gates, asynchronous
  monitoring and separate-process SQLite recovery were executed successfully.
  Recovery reused one generation-task execution; monitoring reported five requests,
  error rate 0.2, quality coverage 1.0 and delivered-response grounding 1.0.
- Baseline scored 1.0 on all six metrics; the wrong-product candidate scored
  exact match 5/6 and was rejected before delivery and by the release gate.
  No package installation, paid service, cloud upload or actual model inference
  was used for Day 15 verification. Optional Ollama/cloud paths remain unverified.
- An existing no-network test assumed exactly 12 scripts; its selection now
  explicitly covers those original local-default scripts, excluding the earlier
  learner-requested cloud-only Day 14 script 08. Previous exercises are unchanged.

## Integrated Day 14 example requested by the learner

- Added script 08: root `.env` loading, a two-node LangGraph, `@traceable`
  instrumentation, four synthetic answers and optional hosted evaluation.
- Added python-dotenv 1.2.4 to the existing virtual environment and dependency
  files. The ignored `.env` contains an empty key for private learner setup.
- Learner demonstrated the earlier hosted experiment in the UI: four completed
  runs with exact-answer scores of 1.0. This does not mark the unit mastered.
- Script 08 hosted verification remains pending private key setup. Learner
  understanding and independent exercise completion remain unconfirmed.
- Mentor ran all four script 08 answers successfully with socket connections
  blocked, and verified `.env` is ignored by Git. No cloud upload was performed
  during this verification.

- Current phase: 5 — Integration and production architecture.
- Current day: 15 (explicitly requested by the learner).
- Current lesson: Day 15 study sequence, beginning with services and main.py.
- Completed concepts: ChatOllama wraps Ollama for programmatic model calls; model and temperature configuration; invoke() sends a request and returns a response; temperature controls next-token selection randomness; learner confirmed that ge means greater than or equal to; learner confirmed the AIMessage content -> JSON parsing -> dictionary -> Pydantic validation connection; learner confirmed dataclass decorator basics and that dunder means double underscore; learner explained that Pydantic recognizes dataclass structure and that validation methods belong to a separate TypeAdapter; learner traced Runnable output to its wrapped function, explained empty default tags/metadata, and inspected config normalization in installed source; learner confirmed understanding of the function-passing prerequisite and retry example before requesting fallbacks; learner confirmed fallback basics and distinguished tuple-only exception filters from tuple-or-callable retry policies; learner traced retry-then-fallback wrapper execution and requested a two-backup extension; learner confirmed callback registration through configuration and handler inheritance; learner confirmed understanding of the timeout example before requesting additional plain Python async practice.
- Completed exercises: first model-call script executed successfully by the learner; learner tested the async practice timeout at 1, 2, 3, 4, 5 and 6 seconds, observing cancellation through 5 and normal completion at 6. Other independent modifications remain unconfirmed.
- Concepts requiring additional practice: not assessed yet.
- Assessment results: learner correctly summarized the wrapper, configuration, programmatic invocation and response flow; temperature intuition confirmed. Learner connected JSON response content to a parsed Python dictionary and declared Pydantic validation rules; independent validation cases remain pending.
- Next recommended step: study Day 15 one session at a time, starting with configuration, retrieval and the application entry point; confirm understanding before advancing within its study sequence.
- Pending learner request: a larger Field example with a list of constraints and accepted/rejected cases, after the dataclass explanation. Remaining Day 1 topics are not marked complete.

Environment preparation and mentor verification do not count as learner completion.
Only update learning progress after the learner confirms understanding or completes an exercise.

## Day 5 supporting concepts

- Learner explicitly confirmed that defining `__or__` makes `|` available for
  the class. Other dunder methods have examples prepared; understanding is not
  yet confirmed.
- Current clarification: structured output separates the prompt's instructions,
  the schema's field definitions, and the LLM's generated values. Understanding
  of `with_structured_output` and `Relevance` remains pending.
- Follow the supporting-example reading order in the Day 5 README before
  returning to the full reranking pipeline as needed.

## Phase transition

- Learner declared Day 3 finished and requested Day 4.
- Day 3 completion is recorded as learner confirmation, not a claim that every roadmap item has an implementation or independent test result.
- Roadmap gap retained: fake-model automated testing has not yet been implemented. Earlier unconfirmed exercises and the pending Field extension remain open, not silently marked complete.

## Day 4 preparation

- Learner confirmed that the first expression in a list comprehension decides
  what goes into the new list, including a dictionary or Document constructor.
  Learner demonstrated `range(1, 11)` with `if number > 2`, first building empty
  dictionaries and then `{"value": number}` dictionaries. These examples and
  the bridge to row conversion are documented in the Day 4 README and scripts.
  Independent modification of the custom retriever remains unconfirmed.
- Learner described Document as understood/easy and explicitly requested all remaining Day 4 examples together.
- Scripts 02–09 were prepared and mentor-verified; the learner subsequently declared Day 4 done and requested Day 5.
- Real local Ollama embeddings and a live pgvector query were verified using synthetic data in an isolated lab. No earlier RAG database was accessed or modified.

## Day 5 transition

- Learner declared Day 4 completed and explicitly requested Day 5.
- Day 4 completion records learner confirmation; individual unobserved exercise modifications are not claimed as verified.
- First Day 5 lesson introduces RunnableParallel around native BM25 and a semantic retriever, comparing its output with sequential Python calls.
- Mentor ran the first script successfully with local Ollama: both execution paths returned matching ranked IDs. This verification does not mark the lesson learner-completed.
- Learner subsequently requested completion of all remaining Day 5 examples and the full Day 6 set, authorizing preparation together while retaining separate ordered lessons.
- Day 5 scripts 01–06 now cover parallel BM25/semantic retrieval, custom RRF, metadata filtering, local LLM reranking, question/context/source preservation, and a complete hybrid LCEL pipeline.
- All six Day 5 scripts were mentor-run successfully against existing local Ollama models where required. Prompted attribution in the final pipeline is distinguished from evidence validation.
- Day 5 understanding and independent exercises remain pending; no learner completion is inferred from the request to prepare files.

## Day 6 preparation

- Scripts 01–08 cover query rewriting, multi-query retrieval, extractive contextual compression, parent-child retrieval, budgeted context selection, citation generation, grounding validation and retrieval evaluation.
- Each script runs independently; READMEs document problems, types, native Python comparisons, internal behavior, diagrams, exercises, assessment questions and observed local outputs.
- All eight Day 6 scripts were mentor-run successfully. The citation example produced verified extractive output for the supported question and abstained for the unsupported fee question in the observed run. Query variants retrieved both relevant passages after separating the two question aspects.
- Deterministic regression suite: 10 passing checks covering RRF, metadata scope, multi-query identity, compression provenance, parent resolution, context budgets, citation checks, claim grounding and evaluation arithmetic. Tests do not use Ollama.
- Existing gemma3:4b and nomic-embed-text:v1.5 models were reused. No new dependencies, model downloads, paid services, cloud tracing, or existing database access were needed for this preparation.
- Day 6 is prepared for later review, not learner-completed. Earlier pending items and the Day 3 fake-model exercise remain open. Day 7 study has not started; see the separate preparation record below.

## Days 7–9 preparation

- Learner explicitly requested completion of the `03-agents` materials and its
  days together. This authorizes preparation, not a change to current day or
  confirmation of understanding.
- Day 7 has four independent scripts: tool definitions/schemas, message fixtures,
  real local tool requests, and the manual execution loop before `create_agent`.
- Day 8 has four independent scripts: multi-tool agents, custom state,
  structured final responses, and middleware with dynamic runtime prompts.
- Day 9 has six files: expected tool errors, model/tool budgets, permissions and
  hostile-content fixtures, simulated human approval, a local MCP server, and
  a client with direct and agent execution modes.
- All eight Day 7–8 scripts were run successfully, using installed local
  `qwen3:8b` where inference is needed. Tool-capable Qwen3 was reused because
  the installed Gemma 3 models do not advertise tool support.
- Day 9 scripts were run successfully: both call budgets stopped looping,
  forbidden requests were denied, rejection produced zero simulated writes,
  approval produced one, and MCP worked directly and through local Ollama.
- Scripted-model failure tests are explicitly distinguished from actual model
  decisions. The MCP companion server is verified via its client, not by leaving
  a standalone stdio server running.
- Added only the direct dependency `mcp==2.3.0` and its required dependencies to
  the existing virtual environment; existing framework versions were preserved.
  The MCP lesson uses stable SDK APIs with an explicit LangChain wrapper because
  LangChain's newer MCP adapter namespace is currently beta.
- Cloud tracing remains disabled. No paid API, model download, real ticket
  service, private data, legal citation, or CHANIN capstone was used.
- Lesson READMEs contain ordered explanations, types, diagrams, native Python
  comparisons, exercises, assessment questions, sources, and observed outputs.
- The full regression suite now passes 18 checks, including eight new agent/MCP
  checks. Dependency compatibility and lesson-file links were also verified.
- Learner mastery of Days 7–9 remains pending. Days 10–12 are now prepared at
  explicit learner request; see the preparation record below.

## Days 10–12 preparation

- Learner explicitly requested completing LangGraph, filling specific missing
  documentation and pushing the changes. This authorizes preparing the three
  LangGraph units together, without declaring understanding or advancing the
  current learning day.
- Day 10 has three independent scripts covering TypedDict state, partial updates,
  native Python comparison, nodes/edges, START/END, compilation, conditional
  routing and update streaming.
- Day 11 has six scripts covering reducers and parallel joins, bounded cycles,
  Command, dynamic Send fan-out, schema-mapped subgraphs and a deterministic
  supervisor fixture, followed by an explicit model/tool graph agent.
- Day 12 has four scripts covering thread-scoped short-term memory, state/history
  inspection, cross-thread stores, interrupts with approve/reject paths and
  replay behavior, and local SQLite recovery in a separate process. Completed
  task results are reused after the enclosing node fails and restarts.
- All 13 scripts were executed successfully, including both approval decisions
  and separate-process SQLite start/inspect/resume. Graph examples use native
  computation or scripted model fixtures: no actual model reasoning is claimed.
- Added 17 graph checks. The full standard-library suite passes 35 tests,
  including reducer conflict detection, loop boundaries, empty/duplicate fan-out,
  private child schema keys, matched tool IDs, thread/store isolation, invalid
  approval rejection, and cross-process persisted task-result reuse.
- Daily READMEs explain the problem, Python equivalent, component types,
  execution behavior, diagrams, commands, observed outputs, exercises,
  assessment questions, production limitations and official references.
- Preserved the learner's Day 8 inspection edits and documented the current
  expert-audience dynamic prompt, state message count and returned object types.
  Reran all four Day 8 scripts successfully with existing local qwen3:8b:
  arithmetic returned 20, custom state retained Alpha, structured output returned
  Calculation(total=20), and expert middleware printed counts 1/3 then answered 15.
- Reused the existing virtual environment and LangGraph 1.2.25. Added only
  langgraph-checkpoint-sqlite 3.1.3 and its required aiosqlite/sqlite-vec packages;
  existing package versions were preserved. LangGraph is now a direct dependency.
  Dependency compatibility passed; the lock matches the installed environment,
  and all 148 local Markdown links resolve.
- No cloud tracing, paid API, new model, existing database, confidential data or
  CHANIN implementation was used. SQLite lab files are ignored by Git.
- Days 10–12 are prepared and mentor-verified, not learner-completed. Days 13–14
  now have a separate preparation record below; earlier pending exercises and
  the CHANIN capstone remain pending.

## Days 13–14 preparation

- Lesson files are consolidated under `05-langsmith/day-13` and
  `05-langsmith/day-14`. The original empty placeholders and duplicate directory
  layout were removed; navigation, run commands and tests use this single path.

- Learner explicitly requested implementation of both final learning units.
  Materials are prepared together without changing the current learner day or
  inferring understanding of earlier or newly prepared lessons.
- Day 13 has five runnable examples: actual LangSmith SDK run trees in RAM,
  local agent/model/tool inspection with a recovered tool error, token usage and
  latency with explicit cost arithmetic, recording-field allowlists, and a
  hosted tracing script whose default mode prints a plan without any upload.
- Day 14 has seven runnable examples: versioned SDK Example fixtures, stable
  RunEvaluator scoring, separate retrieval/citation/extractive-grounding/tool
  metrics, a structured local Ollama judge, a regression gate, synthetic
  production metrics/alerts, and a hosted dataset/experiment integration whose
  default is a local plan. Two small sibling helpers hold shared fixtures/rules.
- The dataset contains four regression and two holdout cases with authored
  expected answers, source labels and tool names. The deterministic baseline
  scores 1.0; an intentionally wrong-product candidate scores 0.75 and causes
  the release gate to fail with exit code 1 on beta-export.
- Added 16 observability/evaluation regression tests; all 51 repository tests
  pass. The 12 default entrypoints execute with socket, HTTP and upload methods
  blocked, confirming no cloud or other network calls in those paths.
- Verified both optional local Ollama modes using existing gemma3:4b. The
  arithmetic request reported 18 input and 19 output tokens (37 total) and
  approximately 2508 ms in this observed run. Counts/timing are variable.
  The judge returned supported=true for the CSV statement and supported=false
  for the unsupported XML/free statement; this is a wiring observation, not
  a benchmark of judge reliability.
- Added detailed ordered guides with component types, native Python comparisons,
  diagrams, observed outputs, exercises, assessment questions, official sources,
  metric limitations and a production architecture exercise.
- Reused installed LangSmith 0.16.6 and pinned it as a direct dependency. No
  packages, models or cloud services were installed or enabled. Existing virtual
  environment and lock versions were preserved.
  Dependency compatibility and installed-version checks passed; all 185 local
  Markdown links resolve.
- Hosted --upload branches are implemented but not executed. They require a
  private API key and a separately approved cloud session; default execution
  creates no hosted client, dataset or trace. Authentication, ingestion and UI
  verification remain pending that approval. No confidential or legal data was
  used, and no CHANIN capstone or production deployment was implemented.
- Days 13–14 are prepared and locally mentor-verified, not learner-completed.
  Earlier unconfirmed exercises remain open. Completing prerequisite learning
  still requires learner confirmation before the CHANIN capstone.

## CHANIN capstone preparation

- The learner authorized early implementation and prioritized jurisprudence.
  [Start with the TC search walkthrough](06-capstone-chanin/README.md).
  Current study remains Day 5. No prerequisite or capstone completion is recorded.
- Mentor staged eight public TC decisions (52 pages) and checked 14 selected
  excerpts against page text and PDF hashes. Seven new decisions came from
  a partial daily index. This is a small teaching corpus with manual selection.
- Offline scripts, SQLite inspection and separate-process approval and rejection
  were exercised. All 69 repository tests passed, including 17 capstone checks.
  The 23-case offline evaluation scored 23/23 routing, 14/14 TC first hits,
  15/15 complete retrieval, citation IDs, quotes and topic support each, and
  6/6 required abstentions. These are closed-set regression results.
- Live local Qwen3 8B and Nomic embeddings reached review on a TC search and
  two combined searches with the discovered SPIJ stdio get_norm_article tool.
  The amparo lookup passed after allowing indentation differences in amendment
  notes. Gemma had misclassified combined requests and was replaced.
- Legal applicability, current validity and precedent status are unassessed.
  Review decisions are lab actions only. Hosted LangSmith stays disabled.
  The existing environment and installed models were reused.

### Jurisprudence expansion

- The complete TC daily index yielded 247 unique AA and 164 HC PDF links.
  Staged and indexed a fixed sample of 41 decisions (273 pages) with local
  Nomic embeddings. [Page discovery](06-capstone-chanin/README.md#6-search-across-complete-decisions)
  is separate from the 14 curated TC passages available for draft answers.
- Eleven Spanish known-page probes without topic expansion retrieved their
  target in the top five 9 times with BM25, 2 with cosine and 8 with RRF.
  Each probe labels one page only. Other relevant pages may exist.
- All 74 repository tests passed, including 22 capstone checks. Mentor
  verification only. Current learner day and completion remain unchanged.

### Jurisprudence passage experiment

- Indexed 1,249 windows across the same 273 pages using local Nomic embeddings.
  Verified grouped BM25, cosine and RRF ranks plus opt-in passage previews.
- On the original 11 queries, passage RRF recovered 9 targets in five results
  versus 8 for page RRF. On 12 new phrase probes it recovered 9 versus 10.
  Passage BM25 found 11 of 12. These are search diagnostics only.
- All 79 tests passed, including 27 capstone checks. No learner completion
  recorded. The reviewed evidence set and approval requirements are unchanged.

### Literal TC lookup and review

- Added a separate offline literal search across the 41 pinned public decisions.
  It checks extracted-text hashes and exact page offsets, pauses for human
  review and rechecks the source on approval. Topic lookup stays curated.
- Mentor observed three matching pages for «libre tránsito» and verified
  inspection and rejection across processes. The literal regression set
  passed 15 page counts, 12 citation lists and quote checks, 12 review pauses
  and three abstentions. All 84 repository tests passed. No learner advancement.
