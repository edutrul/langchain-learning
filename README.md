# LangChain, LangGraph and LangSmith learning

An incremental personal Python learning project. Follow [ROADMAP.md](ROADMAP.md),
read [PROGRESS.md](PROGRESS.md), and begin with [Day 1](01-langchain-fundamentals/day-01/README.md).
The [CHANIN capstone](06-capstone-chanin/README.md) is prepared for later study.
Start with its TC jurisprudence search example when ready.

## Visual companion

Open [Flow Atlas](visual-guide/Flow-Atlas.html) in your browser for an offline visual
review of Days 1–12: 24 animated concept flows with play/pause, step controls,
component inspection and plain-English inputs and outputs. No quizzes, code
panels, dependencies or cloud services. See [guide instructions](visual-guide/README.md).
LangSmith will be a separate visual guide; learner completion is unchanged.

## Prepared lesson navigation

| Phase | Lesson guides | Preparation status |
| --- | --- | --- |
| Fundamentals | [Day 1](01-langchain-fundamentals/day-01/README.md), [Day 2](01-langchain-fundamentals/day-02/README.md), [Day 3](01-langchain-fundamentals/day-03/README.md) | Incremental examples; earlier roadmap gaps remain recorded in progress |
| Advanced RAG | [Day 4](02-advanced-rag/day-04/README.md), [Day 5](02-advanced-rag/day-05/README.md), [Day 6](02-advanced-rag/day-06/README.md) | Prepared; learner confirmation tracked separately |
| Agents | [Days 7–9](03-agents/README.md) | Prepared |
| LangGraph | [Overview](04-langgraph/README.md), [Day 10](04-langgraph/day-10/README.md), [Day 11](04-langgraph/day-11/README.md), [Day 12](04-langgraph/day-12/README.md) | Prepared at explicit request; 13 independent scripts |
| LangSmith and production | [Overview](05-langsmith/README.md), [Day 13](05-langsmith/day-13/README.md), [Day 14](05-langsmith/day-14/README.md) | Prepared at explicit request; 12 runnable examples, cloud uploads opt-in |
| Architecture mini capstone | [Day 15](05-langsmith/day-15/README.md) | Modular Alpha/Beta application, local evaluation, release gate, monitoring and durable recovery |

For LangGraph, start with Day 10's state/node comparison. These scripts need no
Ollama or other server. Day 12 includes a local SQLite restart example; its guide
explains exactly which memory survives process exit. Preparing later lessons
does not change the learner's current day or mark earlier exercises complete.

## Setup instructions

Use Python 3.11 or newer and local Ollama. Initial verification on 2026-12-02
found Python 3.14.0 and an existing `.venv`, which was preserved.

Commands below assume a terminal in the repository root:

```bash
python3 -m venv .venv  # Only if .venv does not already exist.
source .venv/bin/activate
python -m pip install -r requirements.txt
ollama list
```

If Ollama is stopped, start the Ollama application or run `ollama serve` in a
separate terminal. The first lesson uses the already installed `gemma3:4b`.
On another machine, install it with `ollama pull gemma3:4b` if needed.
No paid API or cloud tracing is needed. If your shell already enables tracing,
run `unset LANGSMITH_API_KEY LANGCHAIN_API_KEY` and
`export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false` before execution.
`.env.example` is a reference; the script does not load `.env` files.

## Run the first exercise

```bash
source .venv/bin/activate
python 01-langchain-fundamentals/day-01/01_chat_model.py
```

In VS Code, select `.venv/bin/python` as your Python interpreter.
Output is generated text explaining LangChain; wording can vary.
The first call may take longer while Ollama loads the model.

Day 1 contains the first local model-call exercise.
[Day 2](01-langchain-fundamentals/day-02/README.md) follows prerequisite order:
special methods, dataclasses, Pydantic validation, then TypeAdapter.
[Day 3](01-langchain-fundamentals/day-03/README.md) starts with RunnableConfig,
tags and metadata in a local string-processing example. Later exercises remain incremental.
[Day 4](02-advanced-rag/day-04/README.md) contains nine ordered examples:
Documents, loaders, splitters, embeddings, vector stores, retrievers, custom
adapters, Chonkie and a live isolated pgvector integration. Its guide lists
service prerequisites and PostgreSQL lab start/stop commands.
[Day 5](02-advanced-rag/day-05/README.md) contains six ordered scripts:
parallel BM25/semantic retrieval, custom RRF, metadata filtering, local LLM
reranking, question/context/source preservation and a hybrid LCEL answer pipeline.
[Day 6](02-advanced-rag/day-06/README.md) contains eight ordered scripts:
query rewriting, multi-query retrieval, contextual compression, parent-child
retrieval, context budgets, citation generation, grounding validation and labeled
retrieval evaluation. Both days were prepared together at explicit learner request.
All examples are independent, use synthetic data and keep cloud tracing disabled.
No concepts or exercises are marked complete before learner confirmation.

Days 5–6 use the existing `nomic-embed-text:v1.5` embedding model and `gemma3:4b`
chat model through local Ollama where indicated in the daily guides. PostgreSQL
is not required for these days. Some scripts perform no inference at all.
The daily READMEs include exercises, input/output types and observed output.

[Agents and tool calling](03-agents/README.md) now includes the prepared Day 7–9
lessons: a manual tool loop, modern `create_agent`, state, middleware, structured
agent responses, reliability, simulated review, and local MCP integration.
These use the already installed tool-capable `qwen3:8b` for inference and the
stable `mcp==2.3.0` SDK for the separate local service. Preparation does not mark
learner completion or advance the current day.

## Deterministic checks

The retrieval, agent, graph, observability, evaluation and capstone checks run without Ollama or external services
and are also discoverable by pytest. MCP checks use an in-process synthetic server;
SQLite recovery checks launch separate processes with a temporary local database.
The Day 13–14 defaults are checked with network and upload methods blocked.
No extra testing dependency is required for this standard-library command:

```bash
rtk proxy .venv/bin/python -m unittest discover -s tests -v
```

## Dependencies

`requirements.txt` pins the direct dependencies for the prepared lessons:
LangChain, Ollama, Pydantic, text splitters, Chonkie, NumPy, psycopg, pgvector,
rank-bm25, the MCP SDK, LangGraph, its SQLite checkpointer and LangSmith.
`requirements-lock.txt`
records the full installed environment, including transitive dependencies.
LangGraph was already installed through LangChain and is now a direct dependency
for Days 10–12. The already installed LangSmith SDK is now also a direct dependency
for Days 13–14. Its local run trees and evaluator contracts require no cloud account.
The two hosted examples print plans by default; cloud use remains disabled until
separately approved. Optional local Ollama usage/judge examples need no paid API.

## Official references

- [ChatOllama](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama)
- [Ollama chat API](https://docs.ollama.com/api/chat)
- [LangChain](https://docs.langchain.com/oss/python/langchain/overview)
- [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangSmith](https://docs.langchain.com/langsmith/home)
