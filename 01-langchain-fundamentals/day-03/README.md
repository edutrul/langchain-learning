# Day 3 — Reliability and execution

## Current lesson: RunnableConfig, tags and metadata

The problem: your application may process the same input several times.
You want to label each execution with its purpose and attempt number without
mixing those labels into the question or other task data.

Native Python can do this by passing a second argument to a function.
LangChain standardizes execution settings through `RunnableConfig`, separate
from the input. This first exercise uses ordinary string processing to make
the distinction visible. No LLM, Ollama server or new dependencies are needed.

Day 3 starts at your explicit request. Earlier unconfirmed topics remain
unconfirmed, including the pending larger Field example from Day 2.
Only this first Day 3 lesson is implemented; retries, fallbacks, callbacks,
timeouts, concurrency and fake-model testing will be introduced incrementally.

## Minimal prerequisite: what is a Runnable?

A Runnable is a LangChain component with an execution interface including
`invoke(input, config=...)`. You already used `invoke()` with ChatOllama.
`RunnableLambda` wraps a Python function to give it that same interface.
Despite its name, it accepts ordinary named functions, not just `lambda`
expressions. Constructing the wrapper does not run the function.

Our function takes a `str`, removes surrounding whitespace and uppercases it:

```python
def clean_title(text: str) -> str:
    return text.strip().upper()
```

- `.strip()` returns a string without leading or trailing whitespace.
- `.upper()` returns an uppercase string.
- `-> str` declares the return type. It does not perform conversion itself.

Calling `clean_title(title)` is the native Python version. The configured
wrapper performs the same operation while showing execution labels.

```python
step = RunnableLambda(clean_title_with_config)
result = step.invoke(title, config=run_config)
```

Passing `clean_title_with_config` without parentheses supplies the function
object. Adding parentheses would attempt to call it immediately.

## Task input versus execution settings

```python
title = "  LangChain learning  "
run_config: RunnableConfig = {
    "tags": ["day-03", "practice"],
    "metadata": {"exercise": "runnable_config", "attempt": 1},
}
```

| Value | Python type | Responsibility |
| --- | --- | --- |
| `title` | `str` | Data the component processes |
| `run_config` | `dict`, described by RunnableConfig | Settings for this execution |
| `tags` | `list[str]` | Short labels for grouping and filtering runs |
| `metadata` | `dict` with string keys | Descriptive key/value information about a run |
| `result` | `str` | Value returned by our wrapped function |

`RunnableConfig` is a `TypedDict` definition: it describes allowed dictionary
keys for typing purposes. It is not a Pydantic model, and its annotation does
not validate arbitrary data at runtime. We provide only tags and metadata;
other execution settings are optional.

Tags and metadata describe runs and can be passed to callbacks or tracing
systems. Merely setting them does not activate cloud tracing. Keep external
tracing disabled for this local lesson. If your terminal already enables it,
run `export LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false` first.
Do not put credentials or confidential information in tags or metadata.

In this example, the function prints these labels to show that they arrived.
It does not use them to build the returned title. Changing `attempt` also does
not cause retries: it is a descriptive number we supply manually.

```text
Task data: title (str) --------------------+
                                         +-> step.invoke -> cleaned title (str)
Execution settings: run_config (dict) -----+
```

```mermaid
sequenceDiagram
    participant App as Your Python code
    participant Runnable as RunnableLambda
    participant Function as Wrapped Python function

    App->>Runnable: invoke(title, config=run_config)
    Note over Runnable: Prepare execution config and callback context
    Runnable->>Function: clean_title_with_config(title, config)
    Note over Function: Display tags and metadata
    Function-->>Runnable: cleaned title (str)
    Runnable-->>App: result (str)
```

LangChain recognizes the wrapped function's `config` parameter and supplies
the execution configuration. Without an explicit config, it supplies defaults.
The received dictionary can also contain framework-managed keys; we print
only tags and metadata. `config.get("tags", [])` reads the tags or an empty
list if the key is absent. The metadata fallback `{}` is an empty dictionary.

## Why invoke() does not return an AIMessage here

`invoke()` is a shared method name, not a promise of one output type.
ChatOllama generates assistant messages and returns an `AIMessage`.
This Runnable wraps a function returning `str`, so its result is a string.
There is no `result.content` in this example. `type(result).__name__` prints
`str`, allowing you to inspect that distinction directly.

## Run

From the repository root:

```bash
source .venv/bin/activate
python 01-langchain-fundamentals/day-03/01_runnable_config.py
```

Case 1 calls the plain Python function. Case 2 invokes the Runnable with
explicit labels. Case 3 invokes it with default configuration. The returned
title is `LANGCHAIN LEARNING` in all three cases for the original input.
The script includes the verified terminal output as comments.

## Your independent exercise

1. Change only the `tags` and metadata `attempt` value. Predict what changes,
   run the script and compare the labels and returned title.
2. Change `title` to `"  Python practice  "`. Predict the result, then run.
3. Add a metadata key `"source": "terminal"`. Observe which case prints it.

Keep these changes small and write your observations in a comment. There are
no retry loops or model calls hidden in this exercise.

## Understanding check

1. Which argument is the task data, and which contains execution settings?
2. Why does this `invoke()` return a string rather than an `AIMessage`?
3. Does setting metadata `attempt` to 3 execute the function three times?

Stop here and share your observations before we implement the next concept.

## Official references

- [RunnableConfig](https://reference.langchain.com/python/langchain-core/runnables/config/RunnableConfig)
- [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda)
