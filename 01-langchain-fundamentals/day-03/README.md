# Day 3 — Reliability and execution

## Python prerequisite: passing a function without calling it

Start with [00_function_as_argument.py](00_function_as_argument.py) before
returning to the RunnableConfig and retry exercises:

```bash
python 01-langchain-fundamentals/day-03/00_function_as_argument.py
```

The problem: we want another object to run our function later. Passing the
function's result would be too early. Python treats a function as an object,
so a variable or argument can refer to the function itself.

```python
saved_function = clean_title      # Function object, no execution.
result = saved_function("hello")  # Execute it, result is str.
```

Our small `PythonStep` class stores the function in `self.function` during
initialization. Its `invoke()` method later calls `self.function(text)` and
returns the result. The name `invoke` is an ordinary method name here, not a
special Python keyword. We chose it to mirror the LangChain example.

```text
PythonStep(clean_title)
    -> __init__ receives the function
    -> stores self.function = clean_title
    -> no clean_title execution yet

step.invoke("hello")
    -> calls self.function("hello")
    -> clean_title returns "HELLO"
    -> invoke returns that same string
```

| Expression | Meaning |
| --- | --- |
| `clean_title` | The function object |
| `clean_title("hello")` | Execute the function and get its result |
| `PythonStep(clean_title)` | Store a function inside our teaching wrapper |
| `step.invoke("hello")` | Execute that stored function through the wrapper |
| `RunnableLambda(clean_title_with_config)` | Same function-passing pattern in LangChain |

Do not substitute `PythonStep(clean_title("hello"))`: that calls the function
immediately and passes a string into the wrapper. Calling that string later
fails because strings are not callable. Simply writing `clean_title()` also
fails here because the required `text` argument is missing.

`PythonStep` is only a small analogy, not a reimplementation of LangChain.
It provides no configuration injection, retries or framework behavior. Its
`function` parameter expects a callable; in this example it accepts a string
and returns a string. `Callable` means something that can be called with `()`.

### Your independent Python exercise

Define `add_exclamation(text)` to return the supplied text followed by `!`.
Create another `PythonStep` with that function, invoke it with `"hello"`, and
print the result. Keep the current clean_title examples for comparison.

1. Why do we pass `clean_title` instead of `clean_title("hello")`?
2. Does storing a function execute its body?
3. What does the wrapper's `invoke()` return?

Pause for feedback here before returning to retries.

## Lesson 1 purpose: separate task input from execution settings

The problem: your application may process the same input several times.
You want to label each execution with its purpose and attempt number without
mixing those labels into the question or other task data.

Native Python can do this by passing a second argument to a function.
LangChain standardizes execution settings through `RunnableConfig`, separate
from the input. This first exercise uses ordinary string processing to make
the distinction visible. No LLM, Ollama server or new dependencies are needed.

Day 3 starts at your explicit request. Earlier unconfirmed topics remain
unconfirmed, including the pending larger Field example from Day 2.
Day 3 currently contains the Python prerequisite, config, retry, fallback,
combined recovery, callbacks, timeouts and concurrency lessons. Fake-model
testing remains before Day 3 completion.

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

## Lesson 1 follow-up: return types and config normalization

You traced the return value correctly: `invoke()` calls our configured function,
which calls `clean_title()` and returns its string. `type(result)` is the class
`str`; `type(result).__name__` is the text `"str"`. With no explicit config in
this standalone call, LangChain supplies `tags=[]` and `metadata={}`. Those
keys exist, so `.get()` reads them rather than using its fallback arguments.
Inherited configuration in a nested run can differ from these standalone defaults.

RunnableConfig supports more than tags and metadata: it also describes keys
such as `run_name`, `run_id`, `callbacks`, `max_concurrency`, `recursion_limit`
and `configurable`. A valid Python dictionary is not necessarily passed
through unchanged: LangChain normalizes it before invoking your function.

In your installed version, an unknown non-None top-level key such as
`additionalMetadata` is moved into `configurable`. Thus a top-level lookup
returns its `{}` fallback, while this lookup finds the supplied value:

```python
config.get("configurable", {}).get("additionalMetadata", {})
```

For descriptive run information, prefer the supported metadata dictionary:

```python
run_config = {
    "tags": ["practice"],
    "metadata": {"note": "Additional information about this run"},
}
```

Use `configurable` for custom runtime settings your code actually consumes.
An unknown top-level key accepted at runtime is still outside RunnableConfig's
declared fields and may be flagged by a type checker. You verified this
normalization behavior by inspecting the installed `config.py`.

## Lesson 2 purpose: recover from temporary failures with bounded retries

A call can fail temporarily even when its input is valid: a service might time
out or be briefly unavailable. Catching an exception lets the application handle
the failure, but catching it alone does not run the operation again. A retry
explicitly repeats the operation, with a limit so it eventually stops.

Run the new independent script:

```bash
python 01-langchain-fundamentals/day-03/02_retries.py
```

It simulates an operation that raises `TimeoutError` on attempts 1 and 2, then
returns a string on attempt 3. No actual service is called and no clock-based
timeout is implemented. The counter is deterministic, reset before each case,
and intentionally simplified for sequential learning; it is not suitable as
shared state for concurrent production requests.

### Native Python versus the LangChain wrapper

In native Python you could write a loop and catch only the temporary failure:

```python
for attempt in range(3):
    try:
        result = simulate_request("hello")
        break  # Stop after success.
    except TimeoutError:
        if attempt == 2:
            raise  # Re-raise on the final allowed attempt.
```

The LangChain equivalent packages that execution policy as a new Runnable:

```python
reliable_step = step.with_retry(
    retry_if_exception_type=(TimeoutError,),
    stop_after_attempt=3,
    wait_exponential_jitter=False,
)
result = reliable_step.invoke("hello")
```

- `with_retry()` creates a new wrapper; it does not modify `step` or execute it.
- `(TimeoutError,)` is a one-item tuple of exception classes to retry. The
  trailing comma creates the tuple. Other exception types are not retried.
- `stop_after_attempt=3` means three total attempts, including the first call.
  It does not mean three retries after the first call.
- `wait_exponential_jitter=False` removes waits for this local demonstration.
  In real service calls, waiting with backoff and jitter helps avoid repeatedly
  hitting a struggling service. This setting is a teaching simplification.
- On success, the wrapper returns the original component's result (`str` here).
- When the attempt limit is reached, the final `TimeoutError` is raised to the
  caller. Our outer `try`/`except` handles it and prints the failure.

Unlike the earlier metadata `attempt` field, this wrapper actually repeats the
function. The metadata field was only a label, not an execution instruction.

```text
invoke(input)
    -> attempt 1 -> TimeoutError -> retry
    -> attempt 2 -> TimeoutError -> retry
    -> attempt 3 -> success -> return str

limit of 2 instead:
    -> attempt 1 -> TimeoutError -> retry
    -> attempt 2 -> TimeoutError -> raise final error -> caller handles it
```

| Case | Expected behavior |
| --- | --- |
| No retry | One failed attempt, caught by caller |
| Maximum 3 attempts | Two failures, then returns `HELLO` |
| Maximum 2 attempts | Two failures, then caller handles the final exception |

Retries are appropriate for failures that might resolve on another attempt.
Invalid field values and programming errors generally need correction.
Retry only the failing component when possible: repeating a whole workflow
can duplicate earlier actions, so consider whether repeating an operation has
side effects before wrapping it. This example has no external side effects.

### Your retry exercise and questions

Change only Case 3's limit from 2 to 3. Predict the result, then run. Next try
5: observe whether the wrapper stops immediately after success. Do not change
the failure rule while comparing the limits.

1. Does `stop_after_attempt=3` mean three calls total or four?
2. What is the difference between catching an error and retrying the operation?
3. Would retrying the same negative page count fix a validation error?

Stop here and share your observations before we add fallbacks.

## Lesson 3 purpose: switch to an alternative after a failure

Retries repeat the same operation. Fallbacks try a different operation when a
selected error occurs. A temporary service failure might outlast your retry
limit; an alternative can keep the application useful. A fallback might be
another local model or another retrieval implementation. We simulate the
mechanism with small functions before introducing real service dependencies.
No cloud service is enabled or required.

```bash
python 01-langchain-fundamentals/day-03/03_fallbacks.py
```

### Native Python versus the LangChain wrapper

Without LangChain you could select the backup with ordinary exception handling:

```python
try:
    result = primary_operation(text)
except TimeoutError:
    result = backup_operation(text)
```

LangChain packages this policy in a new Runnable:

```python
primary = RunnableLambda(primary_operation)
backup = RunnableLambda(backup_operation)
resilient_step = primary.with_fallbacks(
    [backup],
    exceptions_to_handle=(TimeoutError,),
)
result = resilient_step.invoke(text)
```

- `with_fallbacks()` creates a wrapper. It does not run or modify the original
  `primary` Runnable. The name `resilient_step` is our variable name, not an API.
- `[backup]` is a list of alternatives. With multiple alternatives, LangChain
  tries them in the supplied order until one succeeds, for handled failures.
- `(TimeoutError,)` is the tuple of errors that trigger this policy. It does
  not catch ValueError here. Choosing specific exceptions avoids treating every
  programming or input error as a reason to switch implementations.
- By default, the backup receives the same input, not the primary's error or
  partial output. This example uses string input throughout.
- Once an operation succeeds, its result is returned and no later fallback runs.
- If all alternatives fail with handled errors, this invocation raises the
  first handled error. An unhandled exception can escape immediately.

| Component | Input | Successful output | Errors in this example |
| --- | --- | --- | --- |
| Primary | `str` | `str` prefixed with Primary | TimeoutError for literal `"offline"`, ValueError for empty text |
| Backup | Same input `str` | `str` prefixed with Backup | None in its original implementation |
| Fallback wrapper | `str` | Successful operation's `str` | Exceptions not recovered by its policy |

`"offline"` is a deliberate simulation switch, not a real network status.
The backup receives this exact string, which is why it returns `Backup: OFFLINE`.
Prefixes make the selected implementation visible. In production, keep
alternative outputs compatible with the same application contract and decide
whether callers need explicit source/degradation information.

```mermaid
sequenceDiagram
    participant App as Your Python code
    participant Policy as Fallback wrapper
    participant Primary as Primary Runnable
    participant Backup as Backup Runnable

    App->>Policy: invoke(text)
    Policy->>Primary: invoke(text)
    alt Primary succeeds
        Primary-->>Policy: Primary result (str)
        Policy-->>App: Return primary result
    else Primary raises handled TimeoutError
        Primary-->>Policy: Raise TimeoutError
        Policy->>Backup: invoke(same text)
        Backup-->>Policy: Backup result (str)
        Policy-->>App: Return backup result
    else Primary raises unhandled ValueError
        Primary-->>Policy: Raise ValueError
        Policy-->>App: Propagate error without calling backup
    end
```

### The three cases

1. `"hello"`: primary returns successfully. Backup is not called.
2. `"offline"`: primary raises TimeoutError. Backup receives the same input
   and returns a string. The caller receives the backup's result.
3. `""`: primary raises ValueError. The fallback policy does not handle it,
   so our outer `try`/`except` catches it. The script finishes normally.

The script includes verified output comments and labels showing which function
ran. Fallback is triggered by an exception, not merely by text you consider a
poor answer. An unwanted but successfully returned string does not trigger it.

This lesson keeps retries and fallbacks separate. They can later be composed:
retry a primary within a limit, then try an alternative. Repeating operations
or switching providers can have costs or side effects, so keep the policy
explicit and choose alternatives authorized for your application.

### Your fallback exercise and questions

Change Case 2's input from `"offline"` to `"hello"`. Predict which function
runs, then execute the file. Next, change the backup to raise TimeoutError.
Wrap the Case 2 invocation in `try`/`except TimeoutError` and inspect the final
error when both fail. Keep the first version available for comparison.

1. How is a fallback different from a retry?
2. Does the backup receive the original input or the primary's partial result?
3. Why does empty text trigger no backup in our chosen policy?

Stop here for feedback. No new concept is marked complete just because the
mentor created or verified this script.

## Lesson 4 purpose: retry the primary, then use a backup

You have seen retries and fallbacks separately. Now compose them so a primary
operation gets a limited chance to recover before the application switches
to an alternative. Run:

```bash
python 01-langchain-fundamentals/day-03/04_retry_then_fallback.py
```

The example creates the wrappers in two steps to make their order visible:

```python
retrying_primary = primary.with_retry(
    retry_if_exception_type=(TimeoutError,),
    stop_after_attempt=3,
    wait_exponential_jitter=False,
)
resilient_step = retrying_primary.with_fallbacks(
    [backup],
    exceptions_to_handle=(TimeoutError,),
)
result = resilient_step.invoke("hello")
```

This is equivalent to chaining
`primary.with_retry(...).with_fallbacks([backup], ...)`.
The fallback wrapper surrounds the retry wrapper. Both policy-building calls
return new Runnables; neither executes the underlying function yet.

```text
resilient_step.invoke(original input: str)
    -> retrying_primary
        -> primary attempt 1
        -> primary attempt 2 if the first raises TimeoutError
        -> primary attempt 3 if the second raises TimeoutError
    -> if primary succeeds: return its str, do not run backup
    -> if all attempts raise TimeoutError:
        -> backup(original input: str), once
        -> return backup's str if it succeeds
```

The script uses `failures_before_success` to control a deterministic simulation
and an `attempts` counter to show each call. These are ordinary global Python
variables, not LangChain settings. Each case resets the counter. They keep
this sequential demonstration readable and are not a design for concurrent
service state. No actual service timeout or retry delay is involved.

| Case | Simulated failures before success | Allowed primary attempts | Result |
| --- | --- | --- | --- |
| 1 | 2 | 3 | Primary succeeds on attempt 3, backup unused |
| 2 | 3 | 3 | Primary never reaches success within its limit, backup runs once |

In Case 2, primary could succeed on a fourth call in our simulation, but the
policy permits only three calls. It stops and delegates to the backup instead.
The backup receives the original `"hello"`, not an error message or the primary's
partial output. All components use the same `str -> str` contract.

### Order matters

`primary.with_retry(...).with_fallbacks([backup], ...)` retries only the primary
before switching. The backup has no retry policy in this design.
Reversing the wrappers would retry the whole primary-plus-fallback operation
when that combined operation raises a selected exception. That could rerun
both operations, rather than applying the policy shown here.

If you want a backup to have its own retries, explicitly wrap that backup too.
We do not do that in this exercise. If both primary and backup fail, the call
can still raise an exception; fallback does not guarantee success. Keep retry
limits, acceptable errors and repeatable operations explicit.

### Why the comma in (TimeoutError,) matters

You found the distinction in the installed method signatures:

- `(TimeoutError,)` is a one-item tuple listing exception classes.
- `(TimeoutError)` is just the class, not a tuple.
- `exceptions_to_handle` requires a tuple, so the bare class causes a validation error.
- In this installed version, `retry_if_exception_type` also accepts a callable
  predicate taking an exception and returning a boolean. An exception class is
  callable, so removing the comma can be accepted but changes its meaning.
  Calling the class produces a truthy exception object rather than checking
  whether the original error is a TimeoutError. An unrelated ValueError was
  retried in our verification with that bare-class policy.

Use the tuple form in both policies when you intend exception-type filtering.
A successful run without the comma is not evidence that the filter is correct.

### Your combined exercise and questions

Change the primary attempt limit from 3 to 2. Predict both case results, run,
and compare with the original output comments. Then restore the limit to 3
and change Case 1's failure count to 0: does the backup run at all?

1. In Case 2, how many times does primary run before the backup starts?
2. Does this configuration retry the backup?
3. What changes if the primary succeeds on its first attempt?

Pause here for feedback before adding another reliability concept.

## Lesson 5 purpose: try two backups in order

The single-backup example remains in `04_retry_then_fallback.py`. This new,
independent example adds a second alternative so you can see the ordering and
early-stop behavior without changing the earlier lesson:

```bash
python 01-langchain-fundamentals/day-03/05_two_backups.py
```

```python
resilient_step = retrying_primary.with_fallbacks(
    [backup_one, backup_two],
    exceptions_to_handle=(TimeoutError,),
)
```

The fallback argument is an ordered Python list. The wrapper tries the primary
with its retry policy first, then backups from left to right for handled failures.
Each successful result stops execution immediately. It does not call all
backups and compare their answers, nor does it run them in parallel.

```text
Case 1:
primary attempt 1 -> TimeoutError
primary attempt 2 -> TimeoutError
primary attempt 3 -> TimeoutError
    -> backup 1 -> TimeoutError
        -> backup 2 -> success -> return its str

Case 2:
primary attempt 1 -> TimeoutError
primary attempt 2 -> TimeoutError
primary attempt 3 -> TimeoutError
    -> backup 1 -> success -> return its str
        backup 2 is never called
```

`first_backup_available` is a Python boolean controlling our local simulation.
`False` makes backup 1 raise a TimeoutError; `True` lets it return a string.
It is not a LangChain setting or a real network availability check.
`primary_attempts` counts actual primary calls and resets before each case.
These globals are teaching simplifications for a sequential script.

The original input `"hello"` reaches each operation. No backup receives another
operation's partial output. Neither backup has a retry wrapper, so each can
run at most once per invocation. Here only TimeoutError is handled; an unrelated
exception propagates instead of moving to the next backup. If all alternatives
fail with handled exceptions, the wrapper ultimately raises the first handled
error rather than manufacturing a successful answer.

| Case | Primary calls | Backup 1 calls | Backup 2 calls | Returned result |
| --- | --- | --- | --- | --- |
| Backup 1 unavailable | 3 | 1 | 1 | `Backup 2: HELLO` |
| Backup 1 available | 3 | 1 | 0 | `Backup 1: HELLO` |

### Your two-backup exercise

Swap the list to `[backup_two, backup_one]`. Predict which operation produces
the result in both cases, then run. Restore the order afterward.

1. Why is backup 2 skipped when backup 1 succeeds?
2. Does a backup get three attempts in this configuration?
3. Would a ValueError from backup 1 trigger backup 2 under this policy?

Stop here for feedback before moving to callbacks. The source contains expected
output comments for the original list order and simulation settings.

## Lesson 6 purpose: observe execution with callbacks

Until now, diagnostic prints lived inside our simulated operations. That makes
processing logic responsible for both doing the work and reporting its lifecycle.
Callbacks let a separate handler observe when a Runnable starts, succeeds or
fails. This makes logging behavior reusable while keeping the operation focused
on its input/output contract.

```bash
python 01-langchain-fundamentals/day-03/06_callbacks.py
```

`clean_title(text)` returns a string or raises ValueError for empty text. It
contains no print statements. `ConsoleEvents` is our separate event observer:

```python
class ConsoleEvents(BaseCallbackHandler):
    def on_chain_end(self, outputs, **kwargs):
        print("[END] Output:", repr(outputs))

handler = ConsoleEvents()
result = step.invoke("hello", config={"callbacks": [handler]})
```

This abbreviated excerpt assumes `step` is the Runnable from the full script.
The source file implements start, end and error hooks as well. Inheritance from
`BaseCallbackHandler` participates in LangChain's handler protocol and supplies
default behavior for events we do not override. Our method names match hooks
LangChain knows to call. The handler is not the task being executed.

### The three hooks

| Hook | When LangChain calls it | Relevant value in this example | Return |
| --- | --- | --- | --- |
| `on_chain_start` | Before the wrapped function runs | Input `str`, plus event context | `None` |
| `on_chain_end` | After successful completion | Output `str` | `None` |
| `on_chain_error` | After the function raises | Exception object | `None` |

The chain-event names apply to this RunnableLambda even though we have only
one function. Chat-model and tool events have other hooks; we are not adding
those yet. Callback payload types depend on the component. Our input/output
payloads are strings, not automatically dictionaries.

`serialized` is framework serialization information passed to the start hook;
we accept it but do not use it. `**kwargs` in a function declaration gathers
extra keyword arguments into a dictionary. LangChain supplies event context,
such as run IDs, and start-event name/tags/metadata. We display selected fields
instead of dumping the full context. Event arguments differ across hooks;
metadata is shown from the start event here.

```python
"callbacks": [handler],
"run_name": "clean_title_demo",
"tags": ["day-03", "callbacks"],
"metadata": {"exercise": "callbacks"},
```

`handler` is a ConsoleEvents instance. The list lets multiple handlers observe
an execution. `run_name` describes the run; it does not rename the function or
change its returned text. Tags and metadata provide context for the observer.
This handler prints to your local terminal, not to a cloud service.

```mermaid
sequenceDiagram
    participant Caller as Your Python code
    participant Run as RunnableLambda
    participant Handler as ConsoleEvents
    participant Work as clean_title

    Caller->>Run: invoke(text, config)
    Run->>Handler: on_chain_start(input and context)
    Run->>Work: clean_title(text)
    alt Valid input
        Work-->>Run: Clean title (str)
        Run->>Handler: on_chain_end(output)
        Run-->>Caller: Return str
    else Empty input
        Work-->>Run: Raise ValueError
        Run->>Handler: on_chain_error(exception)
        Run-->>Caller: Raise ValueError
        Note over Caller: Caller catches it with try/except
    end
```

### Observation is not recovery

Printing in `on_chain_error` reports the exception. It does not turn that
failure into success or replace the caller's exception handler. Our outer
`try`/`except` handles the ValueError so the script can finish normally.
Callback method return values do not replace the processing result here.

Likewise, attaching a handler does not enable retries or fallbacks. Those are
separate execution policies from the previous lessons. The cases remain
separate so you can understand lifecycle events before observing nested retry
and fallback wrappers, which can produce several related events.

### Cases and independent exercise

1. No console handler: the caller prints `HELLO` without our event logs.
2. With handler, valid input: START details, END output, then caller result.
3. With handler, empty input: START details, ERROR event, then the caller's
   handled-error message. There is no successful END event for that failed run.

Change the run name and tags. Predict which lines change, then run. Next,
replace empty input in Case 3 with `"  python  "`. Predict whether the ERROR
callback and the caller's except block run. The result in that last call is
not printed by the caller, but the END callback makes it visible.

1. Who calls `on_chain_start`: our main script or LangChain's execution layer?
2. Does `on_chain_error` prevent the exception from reaching the caller?
3. Which function performs the actual string transformation?

The script includes verified output comments. It prints synthetic exercise
inputs for learning; decide deliberately what data a real logging handler
should record. Cloud tracing remains disabled. Stop here for feedback before
we implement actual timeouts.

## Lesson 7 purpose: enforce a real waiting limit

The earlier scripts raised TimeoutError deliberately. Here a timer expires
while an operation is actually waiting, causing cancellation and a TimeoutError.
We compare native Python with LangChain's asynchronous execution interface.

```bash
python 01-langchain-fundamentals/day-03/07_timeouts.py
```

### The problem and the two durations

An operation could wait much longer than the application can afford. The
operation's duration and the caller's permitted waiting time are separate:

| Setting | Meaning | Case 3 value |
| --- | --- | --- |
| `delay_seconds` | Simulated work/wait duration | 1 second |
| `timeout` | Deadline for completing the awaited operation | 0.05 seconds |

`asyncio.sleep()` simulates waiting without a network call. It suspends the
coroutine, allowing the event loop to process timers. Python's standard-library
`asyncio.wait_for()` enforces the limit. No new dependencies are needed.

### Minimal async vocabulary

- `async def` declares a coroutine function. Calling it creates a coroutine
  object, not its final result, and does not by itself execute its body.
- `await` waits for an awaitable to complete and produces its result, while
  allowing the event loop to run other ready work when the operation suspends.
- `asyncio.sleep(seconds)` is a cooperative asynchronous wait. Do not replace
  it with blocking `time.sleep()` inside this async function: that would block
  the event loop, preventing prompt deadline processing.
- `asyncio.run(main())` runs the top-level coroutine inside an event loop.
- `if __name__ == "__main__"` runs that entry point when executing the file
  directly, rather than when another module imports it.

This script runs the cases sequentially. Async syntax alone does not make
all your operations run in parallel. Concurrency is a separate upcoming lesson.

### Native Python and LangChain

```python
# Native Python:
result = await asyncio.wait_for(simulated_request(0.05), timeout=1.0)

# LangChain wraps the same async function:
step = RunnableLambda(simulated_request)
result = await asyncio.wait_for(step.ainvoke(0.05), timeout=1.0)
```

`RunnableLambda` recognizes the async function. `ainvoke()` is its asynchronous
execution interface: await it to obtain the result. Our function returns a
string on success, so the awaited result is `str`, not an AIMessage.
`wait_for()` is the Python timeout policy around the awaited operation; this
is not a new universal `timeout` key in RunnableConfig.

| Expression | Returns before awaiting | Result after successful await |
| --- | --- | --- |
| `simulated_request(0.05)` | Coroutine object | `str` |
| `step.ainvoke(0.05)` | Coroutine object | `str` |
| `asyncio.wait_for(..., timeout=1.0)` | Coroutine object | Awaited operation's result, or raises on failure |

### What exactly are ainvoke and wait_for?

`ainvoke()` means **asynchronous invocation**: the LangChain Runnable's async
execution method. Calling `step.ainvoke(input)` creates a coroutine object.
Awaiting it executes the operation and gives you the result. In this file,
RunnableLambda wraps an async function, so we use its async execution path.
The synchronous `invoke()` path cannot execute this async-only function.

```python
result = await step.ainvoke(0.05)
# Run the wrapped function and obtain "DONE" (str), with no explicit deadline.
```

`ainvoke()` does not inherently mean "call an LLM", "return AIMessage", or
"enforce a timeout". The wrapped component determines its behavior and output.
Some other Runnable implementations can delegate synchronous work to threads;
do not assume every async interface guarantees cancellation of underlying work.
Our example uses a genuinely cooperative async function.

`asyncio.wait_for()` is a **Python standard-library timeout utility**. It awaits
an operation with a time limit, returning its result if it finishes before the
deadline. Otherwise it requests cancellation, waits for cancellation to finish,
and raises TimeoutError. It does not delay a successful result until the full
timeout has elapsed.

```python
result = await asyncio.wait_for(step.ainvoke(0.05), timeout=1.0)
# ainvoke: the async operation to execute.
# wait_for: enforce the deadline around it.
# await: suspend the current coroutine until result/error is available.
```

```text
step.ainvoke(input)              -> coroutine representing the Runnable call
asyncio.wait_for(..., timeout=1) -> coroutine adding a waiting limit
await ...                       -> result on success, exception on failure
```

This is still **asynchronous**, even though the next line waits for the result.
`await` pauses the current coroutine, not the whole event loop, when the awaited
operation suspends. Other scheduled tasks and the timeout timer can run while
our operation waits. In contrast, blocking `time.sleep()` in that same event
loop thread prevents those tasks from making progress during the sleep.

Consecutive awaits in main still run these cases in order. To overlap separate
operations, schedule them together, as shown in your asyncio.gather practice.
Async execution and concurrent scheduling are related but different ideas.

### What happens when time runs out?

```text
Caller awaits wait_for(step.ainvoke(...), timeout=...)
    -> operation starts
    -> operation suspends at await asyncio.sleep(...)
    -> deadline expires
    -> wait_for requests cancellation of the task
    -> operation receives asyncio.CancelledError
    -> operation logs cancellation and re-raises it
    -> wait_for raises TimeoutError to caller
    -> caller's except block handles the timeout
```

The cancellation exception inside the task and the timeout exception seen by
the caller are different. Bare `raise` re-raises the current exception instead
of replacing or swallowing it. Do not suppress CancelledError casually: async
timeout mechanisms rely on cancellation propagating correctly.

Cancellation is cooperative. `wait_for()` waits for cancellation to complete,
so cleanup can extend elapsed time beyond the configured deadline. It cannot
guarantee that arbitrary blocking work, a thread, or a remote server stops.
For actual model/service calls, use appropriate client-side request timeouts
as well and understand the provider's cancellation behavior. This exercise
establishes the mechanism without claiming to cancel remote inference.

### Cases and expected behavior

1. Native Python: 0.05 seconds of simulated work with a 1-second deadline.
   Completes and returns `DONE`.
2. LangChain `ainvoke`: same durations and successful string result.
3. LangChain `ainvoke`: 1 second of requested waiting with a 0.05-second deadline.
   Prints cancellation and a handled timeout, with no `Operation completed`
   or result line for that case.

These wide timing differences make the intended distinction clear, but timings
remain dependent on scheduling. This is not a timing benchmark.

### Your timeout exercise and questions

Change only Case 3's deadline from 0.05 to 2.0 seconds. Predict the logs, run,
and compare. Restore the original deadline, then shorten Case 3's operation
delay from 1.0 to 0.01 seconds. Explain which duration controls each outcome.

1. Which raises the caller's TimeoutError: our function or asyncio.wait_for?
2. Why can the deadline timer run while asyncio.sleep is waiting?
3. Does cancelling an async wait guarantee that a remote service stops work?

This lesson keeps timeout handling separate from recovery. Later, an async
operation enforcing its own deadline can be wrapped with retries or fallbacks,
using `ainvoke()` and an appropriate timeout exception policy. A deadline
around the entire workflow instead limits that entire workflow, not each attempt.
Stop here for feedback before adding that composition or concurrency.

## Extra Python practice: sequential, concurrent and timed awaits

Your own [00_basic_concept_synchronus.py](00_basic_concept_synchronus.py) now
contains separate functions so you can compare the behavior:

```bash
python 01-langchain-fundamentals/day-03/00_basic_concept_synchronus.py
```

| Function | What it demonstrates | Approximate duration |
| --- | --- | --- |
| `hello()` | Original optional blocking time.sleep example, not run by main | 5 seconds if called |
| `main_sequential()` | Await A fully, then start B | 5 + 2 = 7 seconds |
| `main_concurrent()` | gather schedules both, and waits for both | max(5, 2) = 5 seconds |
| `main_timeout()` | Cancel a 5-second operation with a 1-second deadline | About 1 second plus cancellation processing |

Running the three async cases takes roughly 13 seconds. Exact scheduling can
vary. `async def` alone does not make consecutive awaits concurrent:

```python
await helloAsync("A", 5)
await helloAsync("B", 2)
```

The second line is not reached until the first await finishes. To overlap
these cooperative waits, the comparison uses:

```python
await asyncio.gather(helloAsync("A", 5), helloAsync("B", 2))
```

A runs and suspends while sleeping; B can then run and suspend too. The event
loop resumes each when its wait completes. This is concurrency during waiting,
not parallel CPU computation. The original output comment matched gather's
behavior, not consecutive awaits; the source now shows the correct output for
each case separately.

The trailing comma in `await helloAsync("A", 5),` does not launch another task.
It creates an unused one-item tuple containing the awaited result (None here).
It is removed for clarity. In gather, commas separate coroutine arguments.

The timeout case uses `await asyncio.wait_for(helloAsync("C", 5), timeout=1)`.
C receives CancelledError and re-raises it; the caller handles TimeoutError.
C does not print its completion line for those durations. This timeout limits
a cooperative async wait, not arbitrary blocking work or a remote service.
Try increasing C's deadline to 6 seconds and predict how its output changes.

## Your timeout experiment: limits from 1 through 6 seconds

You ran the practice example while keeping `helloAsync("C", 5)` unchanged
and varying the timeout. These are your reported observations:

| Timeout in seconds | Observed outcome |
| --- | --- |
| 1, 2, 3, 4 | TimeoutError, C cancelled before completion |
| 5 | Also timed out in your run |
| 6 | C completed normally and printed `Finished C` |

The first four limits are shorter than the requested five-second sleep.
Five is a boundary case: `asyncio.sleep(5)` does not promise completion of
its surrounding coroutine within precisely five seconds of the caller starting
the timeout. The task must start, suspend, be scheduled again and finish.
A deadline equal to the requested sleep leaves no margin for that work or
scheduling. Your observed timeout at 5 is therefore unsurprising, but should
not be treated as a universal timing guarantee across executions or machines.

Six seconds provided enough margin in your experiment. The operation completed,
so the `except TimeoutError` block did not run. The timeout is an upper waiting
limit, not a forced delay: a five-second operation with a six-second deadline
does not deliberately wait for the full six seconds.

The source retains `timeout=1` as its original reproducible teaching setting
and now records your experiments in comments beside it. When changing that
number, update the printed case label and error description as needed, so the
text does not misleadingly keep saying "1 second" during other experiments.
No need to repeat all six runs just to document the results you already supplied.

## Concurrency reading order: your warm-ups first

Your two minimal practice files come before the instrumented comparison,
followed by your rate-limiter example. Read and run them in this order:

| File | Purpose | Maximum active operations in this standalone example |
| --- | --- | --- |
| [08_concurrency_basic.py](08_concurrency_basic.py) | Your first minimal abatch warm-up | No explicit cap, four waits can overlap |
| [09_concurrency_limit_two.py](09_concurrency_limit_two.py) | Your second warm-up with an explicit cap | **2** |
| [10_concurrency_comparison.py](10_concurrency_comparison.py) | Sequential, cap 1, then cap 2, with visible active counts | 1, 1, then **2** |
| [11_concurrency_basic_ratelimit.py](11_concurrency_basic_ratelimit.py) | Pace permission acquisition using an in-memory rate limiter | No explicit concurrency cap; rate limiting is separate |

```bash
python 01-langchain-fundamentals/day-03/08_concurrency_basic.py
python 01-langchain-fundamentals/day-03/09_concurrency_limit_two.py
python 01-langchain-fundamentals/day-03/10_concurrency_comparison.py
python 01-langchain-fundamentals/day-03/11_concurrency_basic_ratelimit.py
```

In the second warm-up, `config={"max_concurrency": 2}` means **at most two
operations active at a time**. All four inputs A/B/C/D are still processed,
and their result list remains in input order. Two is not an inherent limit
of abatch; it is the limit you selected for that call.

With each operation sleeping for 5 seconds, no explicit cap lets these four
waits overlap in roughly 5 seconds. The cap of two takes roughly 10 seconds.
These are approximations, not benchmarks. Equal durations may look like two
pairs, but this is a rolling slot limit: as soon as one operation completes,
another can start without waiting for its neighbor to finish.

The earlier names were `09_concurrency_basic.py`, `10_concurrency_basic_2.py`
and `08_concurrency.py`, respectively. Contents and teaching purpose are
preserved, with extra comments and labels explaining the selected maximum.

## Lesson 8 purpose: bound concurrent execution with abatch

Your asyncio.gather practice overlapped independent waits. With many inputs,
starting everything at once may overwhelm local resources or a service.
`max_concurrency` lets the Runnable's batch execution limit the number of
active operations while still processing all inputs.

```bash
python 01-langchain-fundamentals/day-03/10_concurrency_comparison.py
```

This independent example uses no LLM, cloud service or new packages. Each
input has a known local sleep duration: A waits 0.4 seconds, B/C/D each wait
0.1 seconds. Separate start/finish messages show the overlap.

### From one input to a list

```python
result = await step.ainvoke("A")  # One input -> one str.
results = await step.abatch(
    ["A", "B", "C", "D"],
    config={"max_concurrency": 2},
)  # List of inputs -> list of str results.
```

`abatch()` is asynchronous batch execution of the same Runnable for several
inputs. It is not necessarily a provider's native batch endpoint. For our
RunnableLambda, the default implementation schedules asynchronous invocations
and gates active work according to `max_concurrency`.

The installed implementation uses a semaphore through a concurrency helper:
it permits up to the chosen number of operations into the running section.
When one completes, its slot becomes available for another waiting operation.
We do not need to implement that semaphore ourselves for this LangChain example.

| Case | Execution | Observed peak active operations |
| --- | --- | --- |
| 1 | Loop awaiting each ainvoke before starting the next | 1 |
| 2 | abatch with max_concurrency=1 | 1 |
| 3 | abatch with max_concurrency=2 | 2 |

Both first cases process A, then B, then C, then D without overlap. The third
can process other short waits while A is still waiting. A simplified timeline:

```text
Time       0.0        0.1        0.2        0.3        0.4 seconds
Slot 1     A------------------------------------------done
Slot 2     B----------done
                      C----------done
                                 D----------done
```

These are approximate illustrative timings, not measured performance promises.
The example displays operation counts rather than claiming exact elapsed time.
If several tasks become ready together, start/finish log ordering may vary.
Concurrent async waiting does not mean CPU computation runs on multiple cores,
and a real model server may serialize work even if the client makes concurrent
calls.

### Input order versus completion order

With the original delays, A can finish after B/C/D. Nevertheless, `abatch()`
returns outputs aligned with the original input list:

```python
["Result A", "Result B", "Result C", "Result D"]
```

Do not infer completion order from the returned list. Streaming results as
each operation completes is a different interface, not used in this lesson.

### Understanding the instrumentation

`active_requests` counts operations that started but have not finished.
`peak_active_requests` records the largest active count seen in a case.
`global` allows the functions to update those module-level variables.
`max(old_peak, active_requests)` keeps the larger number.

The `finally` block decrements the active count even if the awaited sleep is
cancelled or fails. The code resets both counters only after the previous
case has completed, so cases do not contaminate one another. The globals are
a teaching simplification for a single event loop, not thread-safe production
metrics. A FINISH log in finally means an operation left the active section;
in other scenarios it would not necessarily mean successful completion.

`run_case(..., limit=None)` selects our handwritten sequential branch. That
meaning of None belongs to our helper, not to the LangChain concurrency setting.
`int | None` annotates the two kinds of value our helper accepts.

### What the limit does and does not mean

A limit of 2 still processes all four inputs. It is neither "run only two
inputs" nor "two requests per second." It bounds active invocations for this
batch. It is not a universal process-wide limit across separate batches or
clients, and it is not a deadline or retry setting. Choose a positive integer
that fits the resource and the service you are using.

The example uses success-only operations. By default, errors can propagate
from abatch; do not assume one failed operation automatically cancels every
other operation. Collecting individual exception results with return_exceptions
is a separate option we will explore if needed.

### Your concurrency exercise and questions

Change Case 3's limit from 2 to 3, then 4. Predict and observe the peak active
count. Keep the input list unchanged so you compare only the concurrency limit.
Then restore the limit and make all delays equal to 0.1: does the result list
still line up with the input list even if completion order varies?

1. Does max_concurrency=2 process only two inputs, or all inputs with a limit?
2. Which return order does abatch preserve: input order or completion order?
3. How does this differ from the explicit sequential await loop?

Stop here for feedback. Testing with fake models remains before Day 3 is
complete; this file does not mark concurrency as understood until you confirm.

## Next in order: your rate-limiter practice

Read [11_concurrency_basic_ratelimit.py](11_concurrency_basic_ratelimit.py)
after `08_concurrency_basic.py`, `09_concurrency_limit_two.py`, and
`10_concurrency_comparison.py`. The filename numbering already matches this
progression, so no further rename is needed.

The preceding examples limit how many operations can be active. Your new
example introduces a separate question: how frequently may an operation obtain
permission to start?

| Mechanism | What it controls | What happens after an operation finishes? |
| --- | --- | --- |
| `max_concurrency=2` | At most two active operations for this batch | An active slot becomes available |
| `InMemoryRateLimiter` with `aacquire()` | Permission acquisition according to elapsed time and bucket capacity | A consumed permission is not returned just because the operation finished |

A bucket size of one does not imply at most one operation active. A new
permission can become available while a previously started operation is still
running. Likewise, the rate-limiter file does not impose the concurrency cap
of two from `09_concurrency_limit_two.py`: it would need that explicit batch
configuration too if you wanted both restrictions together.

Follow the files in numerical order to isolate each idea before combining them.
Fake-model testing remains the next unimplemented roadmap topic for Day 3.

## Official references

- [RunnableConfig](https://reference.langchain.com/python/langchain-core/runnables/config/RunnableConfig)
- [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda)

- [Runnable.with_retry](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/with_retry)

- [Runnable.with_fallbacks](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/with_fallbacks)

- [BaseCallbackHandler](https://reference.langchain.com/python/langchain-core/callbacks/base/BaseCallbackHandler)

- [Python asyncio.wait_for and cancellation](https://docs.python.org/3.14/library/asyncio-task.html#asyncio.wait_for)

- [Runnable.abatch](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/abatch)
