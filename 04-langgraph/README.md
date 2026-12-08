# LangGraph — Days 10–12

Problem: a straight LCEL pipeline cannot directly describe every application
that branches, repeats work, shares state, pauses for review, and resumes later.
LangGraph gives you explicit state and control flow. LangChain still supplies
models, tools, messages, and the higher-level `create_agent` used in Day 8.

These materials were prepared together at your explicit request. Study one
script at a time, complete its exercise, and discuss the assessment before
moving on. Preparation and mentor verification do not mark learner mastery.

| Unit | Read in order | Outcome |
| --- | --- | --- |
| [Day 10](day-10/README.md) | Three scripts | State, nodes, edges, compilation, branching, update streaming |
| [Day 11](day-11/README.md) | Six scripts | Reducers, parallelism, bounded loops, Command, Send, subgraphs, agent loop |
| [Day 12](day-12/README.md) | Four scripts | Thread memory, stores, interrupts, SQLite recovery across processes |

```text
Day 10: input -> nodes + state -> output
Day 11:       -> branch / loop / fan-out / delegate
Day 12:       -> checkpoint -> pause or fail -> resume
```

All examples use synthetic data. No model inference, Ollama server, PostgreSQL,
Docker, paid API, cloud account, or legal corpus is required. The agent example
uses scripted messages to make orchestration reproducible. No model is asked to
choose a route in these fixtures. Tracing is disabled inside every script.

## Environment and execution

Use the existing virtual environment. Commands assume the repository root:

```bash
rtk proxy .venv/bin/python -m pip install -r requirements.txt
rtk proxy .venv/bin/python 04-langgraph/day-10/01_state_and_nodes.py
rtk proxy .venv/bin/python -m unittest discover -s tests -v
```

`langgraph` was already installed through LangChain; it is now listed as a direct
dependency because these lessons import it directly. Day 12 adds the local
SQLite checkpointer. Exact verified versions are in `requirements-lock.txt`.
The regression suite uses the standard library `unittest`, matching the existing
tests; installing Pytest is unnecessary for these checks.

In VS Code or PyCharm, use this project's `.venv/bin/python` and run the current
file. For the SQLite script, supply `start`, `inspect`, or `resume` as an argument;
its daily guide gives exact commands. `.local/langgraph/` is ignored by Git.

## Scope and remaining roadmap

Every topic in the Day 10–12 roadmap has an explanation and executable example
in these units. The supervisor is a deterministic delegation fixture, and the
agent loop uses a fake model; neither is a production multi-agent system.
Only the SQLite checkpoint example persists across process exits; the in-memory
store demonstrates cross-thread scope, without durable long-term storage.
Production authentication, retention, distributed workers and external-effect
idempotency remain application responsibilities.

[Days 13–14](../05-langsmith-production/README.md) are now prepared separately.
The CHANIN capstone and earlier unconfirmed exercises remain pending in
[progress](../PROGRESS.md).

Official starting point: [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview).

## Observed verification

- All 13 scripts executed successfully; SQLite was exercised through separate
  start, inspect and resume processes using a temporary database.
- Both approval decisions were executed: rejection created no simulated ticket,
  and approval created exactly one after the pause.
- All 35 repository regression checks passed, including 17 graph checks.
- Package compatibility and exact installed-version lock checks passed.
- All 148 local Markdown links across the project resolved.

These are mentor verification results. They do not record learner completion.
