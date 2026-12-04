# LangChain, LangGraph and LangSmith learning

An incremental personal Python learning project. Follow [ROADMAP.md](ROADMAP.md),
read [PROGRESS.md](PROGRESS.md), and begin with [Day 1](01-langchain-fundamentals/day-01/README.md).
CHANIN is reserved for the capstone after the prerequisite lessons.

## Setup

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
No concepts or exercises are marked complete before learner confirmation.

## Dependencies

`requirements.txt` pins the direct dependencies for the prepared lessons:
LangChain, Ollama, Pydantic, text splitters, Chonkie, NumPy, psycopg and pgvector.
`requirements-lock.txt`
records the full installed environment, including transitive dependencies.
LangGraph and LangSmith packages are dependencies of LangChain; their presence
does not enable a cloud service or advance the course.

## Official references

- [ChatOllama](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama)
- [Ollama chat API](https://docs.ollama.com/api/chat)
- [LangChain](https://docs.langchain.com/oss/python/langchain/overview)
- [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangSmith](https://docs.langchain.com/langsmith/home)
