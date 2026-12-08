# Day 8 — LangChain agents

Problem: Day 7's manual loop works, but every application would otherwise
repeat message accumulation, tool dispatch and routing back to the model.
`create_agent` supplies this orchestration. Study Day 7 first; preparation of
these examples does not confirm understanding or advance your progress.

## 1. Replace the manual loop

[01_create_agent.py](01_create_agent.py) starts with native orchestration:

```python
total = add.invoke({"a": 2, "b": 3})
result = multiply.invoke({"a": total, "b": 4})
```

Here the developer fixes the tool order. The agent version registers both
tools and passes a natural-language request. The model selects names and
arguments, receives each tool result, and decides whether to continue.

```text
input state {messages: [...]}
            |
         model <----------------+
            |                   |
       tool requests?           |
       /           \            |
     yes            no          |
      |              |          |
    tools       return state    |
      |                         |
  ToolMessages -----------------+
```

`create_agent` returns a compiled graph Runnable built on LangGraph, rather
than immediately running the agent. `.invoke` executes it. You do not need
to write a `StateGraph` yet; that is Day 10. When there are tool calls, the
runtime executes the registered tools and appends their replies. With no more
calls, it returns the final state. Tools can run concurrently when independent;
the model must wait for addition before it can correctly request multiplication
using the addition result.

| Component | Input | Output |
| --- | --- | --- |
| `create_agent` | Model, tool list, configuration | Compiled agent Runnable |
| `agent.invoke` | State dictionary with message history | Final state dictionary |
| `state["messages"]` | Attribute lookup | List of message objects |
| Last message after normal completion | Previous model/tool exchanges | Final `AIMessage` |

The example includes a model-call budget and graph recursion ceiling. The
model-call budget counts model calls; the graph recursion ceiling bounds graph
steps, not seconds or individual tools. A budget error is a failed run, not a
completed answer. Timeouts on ChatOllama bound an individual request and are
not an overall task deadline.

Exercise: ask for multiplication followed by addition. Predict the tool order,
then inspect actual `AIMessage.tool_calls` and `ToolMessage` contents. Change
only the question, not the tool implementations.

Assessment: who selected the arguments? Which code executed multiplication?
Why does `create_agent(...)` alone produce no model answer?

## 2. Inspect agent state

Problem: messages are not the only application data you need to carry through
an invocation. You may also need a product identifier or workflow field.

[02_agent_state.py](02_agent_state.py) extends `AgentState` using a TypedDict:

```python
class SupportState(AgentState):
    product: str
```

A TypedDict describes a dictionary's expected keys for typing; it is not a
Pydantic model or automatic authorization rule. The agent's message field has
message-accumulation behavior built into its state schema. The custom `product`
field survives the invocation alongside the message history.

The `before_model` middleware reads that field and prints a message count.
It runs before every model call and returns `None`, so it makes no state update.
The product field is **not automatically inserted into the model prompt**.
The synthetic tool in this example only serves Alpha; a later application
would need explicit trusted scoping when several products exist.

```text
{product: "Alpha", messages: [HumanMessage]}
                    |
       before_model reads state and prints
                    |
          model -> tool -> model
                    |
{product: "Alpha", messages: [human, ai, tool, ai]}
```

| Component | Input | Output |
| --- | --- | --- |
| `inspect_state` hook | `SupportState`, runtime | `None` (no update) |
| `lookup_export_help` | No arguments | Synthetic documentation `str` |
| Agent invocation | `product: str`, message list | State retaining both keys |

Plain Python would carry a dictionary explicitly while appending messages.
The agent runtime performs the state transitions. This script has no
checkpointer: a separate invocation does not automatically remember this one.

Exercise: add a `request_label: str` state field and print it in the hook.
Assessment: does a state field automatically become model-visible? Is this
custom state a durable conversation database?

## 3. Structure the final agent response

Problem: downstream Python needs a reliable object shape after the agent has
finished using its tools.

[03_structured_agent_response.py](03_structured_agent_response.py) defines a
Pydantic `Calculation` and sets `response_format=ToolStrategy(Calculation)`.
The model first requests the real `add` tool. For its final answer, it supplies
the fields of `Calculation` through a structured-response tool mechanism.
The agent runtime parses and validates that response and exposes it under
`state["structured_response"]`.

```text
messages -> agent -> add returns 20
               |
          model fills Calculation fields
               |
       Pydantic validates the response
               |
state["structured_response"] = Calculation(total=20, explanation="...")
```

This differs from Day 5's `model.with_structured_output(...)`: here the agent
must manage operational tools AND its final-response contract across a loop.
An alternative strategy is provider-native structured output when supported;
this example explicitly selects `ToolStrategy` for the local tool-capable model.

| Component | Input | Output |
| --- | --- | --- |
| `ToolStrategy` | Pydantic class | Agent response-format configuration |
| `add` | Two integers | `int` |
| Agent `.invoke` | Message state | State including `structured_response` |
| `state["structured_response"]` | Field lookup | `Calculation` instance |

The LLM generates `total` and `explanation`; Pydantic checks the declared types
and constraints. It does not prove the total agrees with the tool. The example
prints the value so you can compare it with the requested arithmetic. Framework
validation feedback can cause additional model turns; the configured budget
still applies.

Exercise: add a required `operation: str` field and update the prompt to explain
its meaning. Inspect the resulting object rather than parsing message text.
Assessment: which returned state key contains the Pydantic instance? Does the
schema itself calculate the total?

## 4. Middleware and dynamic prompts

Problem: the same agent should explain its result differently for a beginner
and an experienced caller without rebuilding all its tools.

[04_dynamic_prompt.py](04_dynamic_prompt.py) passes a small `TutorContext`
dataclass through `.invoke(..., context=...)`. A `@dynamic_prompt` middleware
reads `request.runtime.context` and returns the system prompt for that call.

```text
trusted TutorContext(audience="expert")
                    |
       dynamic_prompt(ModelRequest) -> system prompt str
                    |
                model -> tool -> model -> final state
```

| Component | Input | Output |
| --- | --- | --- |
| `TutorContext` | Audience string | Context object |
| `tutor_prompt` | `ModelRequest` with runtime context | System prompt `str` |
| Agent `.invoke` | Message state plus context argument | Final state |

State carries evolving workflow data. Runtime context supplies application
dependencies or caller information for that invocation. The dataclass does not
authenticate a caller; a production service must populate trusted context from
its own verified identity layer. The prompt controls style, not permissions.

Native Python would compute a string and prepend a `SystemMessage` before each
model call. Middleware puts this customization at the correct point in the
agent lifecycle. Day 9 adds a wrapper hook around tool execution.

Exercise: compare `"beginner"` and `"expert"`, predict each printed system prompt,
and inspect the generated answers. Assessment: why should a user message saying
“I am an admin” not automatically become trusted runtime context?

### Current inspection prints and the state/context distinction

The current scripts include your inspection prints. In script 01,
`type(agent)` shows a `CompiledStateGraph`: constructing the agent builds an
executable graph, while `invoke` executes it. In script 02, `result` prints the
whole returned dictionary, including `product` and message objects. In script
03, `state` prints the returned dictionary and the final type lookup confirms
that `state["structured_response"]` is a `Calculation` instance. These debug
prints expose synthetic local data; actual message contents and IDs can vary.

Script 04 now creates `TutorContext(audience="expert")`. Its dynamic prompt
uses `request.runtime.context.audience` to select `"Be concise."` and reads
`len(request.state["messages"])` to include the current conversation message
count. With one addition request, a typical count is `1` before the first model
call and `3` after its tool request and tool result. Counts reflect actual
message objects, including tool exchanges, rather than user turns only. The
system prompt added by middleware is not another entry in that state list.

```text
runtime context: audience="expert" (fixed for this invocation)
state messages: 1 -> model requests tool -> tool result -> 3
                               |
dynamic prompt recomputed before each model call
```

The generated string includes `Conversation message count..: 1` on its first
call; the punctuation comes directly from the script's current debug label.
To compare styles, change the audience to `"beginner"`, rerun and inspect the
new prompt. The audience is not checkpointed conversation state. Changing a
prompt changes model-visible instructions; printing a state value alone does
not make that value part of the model prompt.

## Run and observed verification

Run each script with the existing `.venv` in your IDE, with Ollama running, or:

```bash
rtk proxy .venv/bin/python 03-agents/day-08/01_create_agent.py
rtk proxy .venv/bin/python 03-agents/day-08/02_agent_state.py
rtk proxy .venv/bin/python 03-agents/day-08/03_structured_agent_response.py
rtk proxy .venv/bin/python 03-agents/day-08/04_dynamic_prompt.py
```

Verified with local `qwen3:8b` and tracing disabled:

| Script | Observed behavior |
| --- | --- |
| 01 | Selected `add(2, 3)`, then `multiply(5, 4)`; final result `20` |
| 02 | Message count changed from 1 to 3 before model calls; product remained Alpha |
| 03 | Returned a `Calculation` with `total=20` |
| 04 | Current expert prompt printed counts `1`, then `3`; final answer was `The sum of 9 and 6 is 15.` |

Model decisions and wording can vary. Successful mentor runs do not mark the
learner's exercises complete.

## Official references

- [Agents](https://docs.langchain.com/oss/python/langchain/agents)
- [create_agent API](https://reference.langchain.com/python/langchain/agents/factory/create_agent)
- [Structured output](https://docs.langchain.com/oss/python/langchain/structured-output)
- [Middleware hooks](https://docs.langchain.com/oss/python/langchain/middleware/custom)
- [Runtime context](https://docs.langchain.com/oss/python/langchain/runtime)
