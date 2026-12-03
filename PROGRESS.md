# Learning progress

- Current phase: 1 — LangChain fundamentals.
- Current day: 3 (started at the learner's explicit request).
- Current lesson: Day 3 concurrency warm-ups (08_concurrency_basic.py, 09_concurrency_limit_two.py), then 10_concurrency_comparison.py.
- Completed concepts: ChatOllama wraps Ollama for programmatic model calls; model and temperature configuration; invoke() sends a request and returns a response; temperature controls next-token selection randomness; learner confirmed that ge means greater than or equal to; learner confirmed the AIMessage content -> JSON parsing -> dictionary -> Pydantic validation connection; learner confirmed dataclass decorator basics and that dunder means double underscore; learner explained that Pydantic recognizes dataclass structure and that validation methods belong to a separate TypeAdapter; learner traced Runnable output to its wrapped function, explained empty default tags/metadata, and inspected config normalization in installed source; learner confirmed understanding of the function-passing prerequisite and retry example before requesting fallbacks; learner confirmed fallback basics and distinguished tuple-only exception filters from tuple-or-callable retry policies; learner traced retry-then-fallback wrapper execution and requested a two-backup extension; learner confirmed callback registration through configuration and handler inheritance; learner confirmed understanding of the timeout example before requesting additional plain Python async practice.
- Completed exercises: first model-call script executed successfully by the learner; learner tested the async practice timeout at 1, 2, 3, 4, 5 and 6 seconds, observing cancellation through 5 and normal completion at 6. Other independent modifications remain unconfirmed.
- Concepts requiring additional practice: not assessed yet.
- Assessment results: learner correctly summarized the wrapper, configuration, programmatic invocation and response flow; temperature intuition confirmed. Learner connected JSON response content to a parsed Python dictionary and declared Pydantic validation rules; independent validation cases remain pending.
- Next recommended step: review the two learner-authored warm-ups, confirm that max_concurrency=2 caps active operations rather than total inputs, then compare the instrumented example. Fake-model testing remains before Day 3 completion.
- Pending learner request: a larger Field example with a list of constraints and accepted/rejected cases, after the dataclass explanation. Remaining Day 1 topics are not marked complete.

Environment preparation and mentor verification do not count as learner completion.
Only update learning progress after the learner confirms understanding or completes an exercise.
