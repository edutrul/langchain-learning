# Day 7 — Tool calling fundamentals

Prepared for later study, not learner-completed. Read one section, run its
script, complete the exercise, and answer the question before continuing.

## 1. A function the model can request

Problem: Python knows how to call a function, but an LLM needs a description of
which function exists and which arguments it accepts.

[01_tool_definition.py](01_tool_definition.py) compares an ordinary function
with an `@tool`-decorated function:

```python
add_native(2, 3)                  # Ordinary function call.
add.invoke({"a": 2, "b": 3})       # LangChain tool call with argument validation.
```

`@tool` creates a tool object. The function's name, docstring and annotated
parameters become its name, description and input schema. The function body
remains executable Python in your application. It is not sent as code to the
LLM. Inspect the printed JSON Schema: `a` and `b` are required integers.

| Component | Input | Output |
| --- | --- | --- |
| `add_native` | Two Python integers | `int` |
| `add.invoke` with arguments | Dictionary containing `a`, `b` | `int` |
| `add.args_schema.model_json_schema` | No arguments | JSON-compatible dictionary |

Invalid input can fail validation before the body runs. Pydantic may coerce
some values, such as numeric strings; annotations alone do not imply strict
validation or authorization.

```text
dict -> argument validation -> Python function -> int
```

Exercise: add a third required argument `c`, update the function body, and find
which invocation now fails until you update it.

Assessment: what information can the model learn from the schema? Does calling
`add.invoke` require an LLM?

## 2. A request is different from an execution

Problem: the application needs an inspectable representation of the operation
the model wants, and a way to connect the result to that specific request.

[02_tool_messages.py](02_tool_messages.py) constructs a fixture explicitly:

```python
AIMessage(content="", tool_calls=[{
    "name": "add",
    "args": {"a": 2, "b": 3},
    "id": "call_add_1",
    "type": "tool_call",
}])
```

This is not an LLM inference. It teaches the normalized message structure.
An `AIMessage` may contain text, tool calls, or both; empty text does not mean
there is no useful response. `tool_calls` is a list because one response can
request several operations.

Passing only `call["args"]` to this tool returns the integer result. Passing
the full call dictionary to `.invoke` returns a `ToolMessage`; its content
contains the serialized result and `tool_call_id` matches the request ID.
You could instead construct that message yourself after calling the function.

| Component | Input | Output |
| --- | --- | --- |
| `AIMessage` constructor | Content and tool-call dictionaries | `AIMessage` |
| `add.invoke(call)` | Complete normalized tool call | `ToolMessage` |
| `add.invoke(call["args"])` | Arguments only | `int` |

```text
AIMessage.tool_calls[0] -> application executes add -> ToolMessage(call ID)
```

Exercise: change the fixture's arguments and ID. Predict both the result and
the returned message's `tool_call_id`.

Assessment: does constructing the `AIMessage` perform addition? Why do we keep
the call ID instead of relying only on the function name?

## 3. Let a real model request the tool

Problem: the application should not have to choose the arithmetic function and
arguments for every natural-language request.

[03_bind_tools.py](03_bind_tools.py) uses local `qwen3:8b`:

```python
bound_model = model.bind_tools([add])
response = bound_model.invoke(messages)
```

`bind_tools` prepares model invocation with tool definitions. The subsequent
`.invoke` sends messages and schemas to Ollama. The model generates a request,
and LangChain exposes it in `response.tool_calls`. Binding tools does not
execute them or guarantee the model will choose one. The script raises a clear
error if no call is produced, rather than claiming successful tool use.

| Component | Input | Output |
| --- | --- | --- |
| `ChatOllama.bind_tools` | List of tool definitions | Bound Runnable |
| Bound model `.invoke` | `list[BaseMessage]` | `AIMessage` |
| `response.tool_calls` | Attribute access | List of normalized call dictionaries |

```text
messages + add schema -> Ollama -> AIMessage requesting add
                                            |
                                      stop here: no execution
```

Exercise: change the question to another addition. Inspect the generated
arguments. Do not assume model-selected arguments are always correct.

Assessment: where is the actual Python addition performed in this script?

## 4. Write the agent loop manually

Problem: after a tool request, the model needs the result before it can answer
or request another operation.

[04_manual_agent_loop.py](04_manual_agent_loop.py) performs the orchestration
with an ordinary Python `for` loop. It does not use `create_agent`.

```text
SystemMessage + HumanMessage
             |
       bound_model.invoke
             |
       append AIMessage
             |
      tool calls present? -- no --> return final messages
             |
            yes
             |
      dispatch allowed tool
             |
      append ToolMessage -----> next model turn
```

The message list preserves the request AND its reply. A registry maps approved
names to executable tools; never use `eval` on model output. The maximum model
turns and per-response call limit bound the work. An exhausted budget raises
an error instead of presenting an unfinished tool request as a final answer.
Expected tool failure recovery is introduced in Day 9; other failures here
propagate to the caller.

| Component | Input | Output |
| --- | --- | --- |
| `run_loop` | Model, mutable message list, integer turn budget | Completed message list, or exception |
| Registry lookup | Requested tool name | Approved tool object |
| Tool execution | Tool call | `ToolMessage` |
| Completed conversation | Last message | `AIMessage` with final answer |

The application controls the loop and executes functions. The model chooses
what to request next. That runtime decision is the agentic behavior. A fixed
LCEL chain can call an LLM too; that fact alone does not make it a tool agent.

For a reproducible demonstration without inference:

```bash
rtk proxy .venv/bin/python 03-agents/day-07/04_manual_agent_loop.py --demo
```

The fake model replays a predefined tool request and final answer. The tool
still executes real Python, but the scripted final answer is not evidence that
the model interpreted the result. Default mode uses real Ollama inference.

Exercise: add a `multiply` tool yourself and register it. Ask for two operations
where the second depends on the first. Inspect every message and its ID.

Assessment: why must the next model call include the `ToolMessage`? What stops
the loop? What is the difference between a tool name and permission to execute?

## Run and observed verification

Use the existing `.venv` in the IDE, or run from the repository root:

```bash
rtk proxy .venv/bin/python 03-agents/day-07/01_tool_definition.py
rtk proxy .venv/bin/python 03-agents/day-07/02_tool_messages.py
rtk proxy .venv/bin/python 03-agents/day-07/03_bind_tools.py
rtk proxy .venv/bin/python 03-agents/day-07/04_manual_agent_loop.py
```

Mentor verification used the installed `qwen3:8b`, with cloud tracing disabled:

| Script | Observed result |
| --- | --- |
| 01 | Both additions returned `5`; invalid arguments were rejected |
| 02 | Reply content `5`; matching call ID was `True` |
| 03 | Model requested `add(a=17, b=25)`; script executed no tool |
| 04 | Tool returned `42`; second model turn produced a final answer with no calls |

Generated arguments, IDs and wording can vary. These runs do not mark learner
understanding or exercise completion.

## Official references

- [LangChain tools](https://docs.langchain.com/oss/python/langchain/tools)
- [Model tool calling](https://docs.langchain.com/oss/python/langchain/models#tool-calling)
- [Messages](https://docs.langchain.com/oss/python/langchain/messages)
- [ChatOllama](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama)
