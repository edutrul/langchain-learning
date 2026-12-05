# Learning progress

- Current phase: 2 — Advanced RAG integration.
- Current day: 4 (started at the learner's explicit request).
- Current lesson: all remaining Day 4 scripts 02–09 prepared at explicit learner request; next review is 02_document_loaders.py.
- Completed concepts: ChatOllama wraps Ollama for programmatic model calls; model and temperature configuration; invoke() sends a request and returns a response; temperature controls next-token selection randomness; learner confirmed that ge means greater than or equal to; learner confirmed the AIMessage content -> JSON parsing -> dictionary -> Pydantic validation connection; learner confirmed dataclass decorator basics and that dunder means double underscore; learner explained that Pydantic recognizes dataclass structure and that validation methods belong to a separate TypeAdapter; learner traced Runnable output to its wrapped function, explained empty default tags/metadata, and inspected config normalization in installed source; learner confirmed understanding of the function-passing prerequisite and retry example before requesting fallbacks; learner confirmed fallback basics and distinguished tuple-only exception filters from tuple-or-callable retry policies; learner traced retry-then-fallback wrapper execution and requested a two-backup extension; learner confirmed callback registration through configuration and handler inheritance; learner confirmed understanding of the timeout example before requesting additional plain Python async practice.
- Completed exercises: first model-call script executed successfully by the learner; learner tested the async practice timeout at 1, 2, 3, 4, 5 and 6 seconds, observing cancellation through 5 and normal completion at 6. Other independent modifications remain unconfirmed.
- Concepts requiring additional practice: not assessed yet.
- Assessment results: learner correctly summarized the wrapper, configuration, programmatic invocation and response flow; temperature intuition confirmed. Learner connected JSON response content to a parsed Python dictionary and declared Pydantic validation rules; independent validation cases remain pending.
- Next recommended step: follow the Day 4 guide through loaders, splitters, embeddings, vector stores, retrievers, Chonkie and the isolated pgvector integration.
- Pending learner request: a larger Field example with a list of constraints and accepted/rejected cases, after the dataclass explanation. Remaining Day 1 topics are not marked complete.

Environment preparation and mentor verification do not count as learner completion.
Only update learning progress after the learner confirms understanding or completes an exercise.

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
- Scripts 02–09 are prepared and mentor-verified, not marked learner-completed.
- Real local Ollama embeddings and a live pgvector query were verified using synthetic data in an isolated lab. No earlier RAG database was accessed or modified.
