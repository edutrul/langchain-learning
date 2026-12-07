# Learning progress

- Current phase: 2 — Advanced RAG integration.
- Current day: 5 (started at the learner's explicit request).
- Current lesson: Day 5 review starts with 01_parallel_retrieval.py; all Day 5 and Day 6 examples are prepared at explicit learner request. Learner understanding and exercises remain pending.
- Completed concepts: ChatOllama wraps Ollama for programmatic model calls; model and temperature configuration; invoke() sends a request and returns a response; temperature controls next-token selection randomness; learner confirmed that ge means greater than or equal to; learner confirmed the AIMessage content -> JSON parsing -> dictionary -> Pydantic validation connection; learner confirmed dataclass decorator basics and that dunder means double underscore; learner explained that Pydantic recognizes dataclass structure and that validation methods belong to a separate TypeAdapter; learner traced Runnable output to its wrapped function, explained empty default tags/metadata, and inspected config normalization in installed source; learner confirmed understanding of the function-passing prerequisite and retry example before requesting fallbacks; learner confirmed fallback basics and distinguished tuple-only exception filters from tuple-or-callable retry policies; learner traced retry-then-fallback wrapper execution and requested a two-backup extension; learner confirmed callback registration through configuration and handler inheritance; learner confirmed understanding of the timeout example before requesting additional plain Python async practice.
- Completed exercises: first model-call script executed successfully by the learner; learner tested the async practice timeout at 1, 2, 3, 4, 5 and 6 seconds, observing cancellation through 5 and normal completion at 6. Other independent modifications remain unconfirmed.
- Concepts requiring additional practice: not assessed yet.
- Assessment results: learner correctly summarized the wrapper, configuration, programmatic invocation and response flow; temperature intuition confirmed. Learner connected JSON response content to a parsed Python dictionary and declared Pydantic validation rules; independent validation cases remain pending.
- Next recommended step: work through Day 5 scripts 01–06 in order and discuss each assessment, then study the prepared Day 6 scripts 01–08. Preparation does not mark these lessons complete.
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
- Learner mastery of Days 7–9 remains pending. Day 10 is not implemented.
