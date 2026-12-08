# Day 10 — Graph fundamentals

Problem: ordinary function composition expresses a fixed sequence well. Once
the next operation depends on accumulated application data, an explicit graph
can make that control flow easier to inspect and maintain. Start here after
reviewing the prepared Day 7–9 lessons; no mastery is inferred from file creation.

## 1. State, nodes, edges and compilation

Run [01_state_and_nodes.py](01_state_and_nodes.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-10/01_state_and_nodes.py
```

The native version starts with `{"number": 6}` and calls two functions, applying
each returned dictionary with `state.update(...)`. The graph registers the same
functions as nodes and connects them with edges:

```text
START -> double -> describe -> END
          |           |
     doubled=12   answer="Double is 12."
```

| Component | Input | Output |
| --- | --- | --- |
| `State` | TypedDict declaration | Expected dictionary keys and value types |
| `double` | State containing `number: int` | Partial update `{"doubled": int}` |
| `describe` | State containing `doubled: int` | Partial update `{"answer": str}` |
| `StateGraph(State)` | State schema | Mutable graph builder |
| `builder.add_node` | Name and callable | Builder registration; no execution |
| `builder.add_edge` | Source and destination | Fixed control-flow connection |
| `builder.compile()` | Completed builder | Executable compiled graph Runnable |
| `graph.invoke` | Initial state dictionary | Final accumulated state dictionary |

`TypedDict` is typing information for a normal dictionary. It does not construct
an object like a dataclass or validate values like Pydantic. This is why we can
declare all three state keys while initially supplying only `number`: later
nodes produce the other channels. Static checking of such partial inputs may
require separate input and update schemas in a larger application. A caller
must still provide the keys each node actually needs. Passing `"six"` does not
automatically become integer `6`; this schema is not an input-validation layer.

Nodes read a snapshot and return updates. A returned `{"doubled": 12}` preserves
`number`; it does not replace the whole state. Without a reducer, an update
replaces the previous value of that particular key. Return changed keys instead
of mutating the input in place.

`START` and `END` are special routing markers, not your Python functions.
Compilation checks graph structure and prepares its execution machinery; it
does not run the arithmetic, verify business correctness, or guarantee a loop
terminates. `.invoke(...)` starts execution. The compiled graph implements the
Runnable interface already encountered in LCEL.

Observed arithmetic: `6 * 2 = 12`. Both paths return:

```text
{'number': 6, 'doubled': 12, 'answer': 'Double is 12.'}
```

Exercise: add a node after `double` that adds `1` to `doubled`, then let
`describe` use that updated value. Make the equivalent change in `native` and
keep their equality assertion. Do this yourself before opening the next script.

Assessment: why does `number` remain in the final result? What is the difference
between a builder and a compiled graph? What would happen if `describe` ran
before a value existed for `doubled`?

## 2. Conditional edges

Problem: a fixed edge always selects the same next node. Some questions should
receive the synthetic export instructions; others should request clarification.

Run [02_conditional_edges.py](02_conditional_edges.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-10/02_conditional_edges.py
```

```text
                  /-> answer  -> END
START -> route --<
                  \-> clarify -> END
```

`route` is a routing callback attached to `START`, rather than a registered work
node. It reads the input state and returns a node name. `Literal` documents the
possible names for type checking and graph introspection; it is not a runtime
security check. Here `.casefold()` makes the substring match case-insensitive.

| Component | Input | Output |
| --- | --- | --- |
| `route` | State with `question: str` | `"answer"` or `"clarify"` |
| `answer` | State | `{"answer": str}` with synthetic instructions |
| `clarify` | State | `{"answer": str}` requesting a supported question |
| `add_conditional_edges` | Source, routing callable | Runtime-dependent connection |

The native equivalent is `if route(state) == "answer": ... else: ...`. The
graph uses the returned string to schedule exactly one of the two nodes.
This is keyword routing, with no model classification or semantic guarantee.
For example, `"do not export"` still matches `"export"`.

Observed output:

```text
Question: How do I EXPORT?
Route: answer
Answer: Synthetic Alpha help: choose Export, then CSV.
Question: What is the price?
Route: clarify
Answer: Please ask about exporting Alpha data.
```

Exercise: add a separate `billing` node and route questions containing
`"billing"` there, keeping unsupported questions on `clarify`. Predict the
branch for a question containing both keywords and choose an explicit priority.

Assessment: does `route` update state? Who chooses the next node in this script?
How would that differ if an LLM produced the classification?

## 3. Observe updates during execution

Problem: the final dictionary hides which node wrote each value. Run
[03_stream_updates.py](03_stream_updates.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-10/03_stream_updates.py
```

```text
START -> clean -> count -> END
          |         |
       update     update
```

| Component | Input | Output |
| --- | --- | --- |
| `clean` | State with `text: str` | `{"text": stripped_string}` |
| `count` | State with cleaned text | `{"count": int}` |
| `graph.stream(..., stream_mode="updates")` | Initial state | Iterator of node-name/update dictionaries |
| `graph.invoke` | Initial state | Complete final dictionary from a new run |

Iterating the stream executes the graph. It is not a replay of a prior
`.invoke`. Here each yielded item identifies a node and only its update.
`stream_mode="values"` instead exposes accumulated state values during execution.
These are graph events, not LLM tokens. No model is involved.

Observed output:

```text
Update: {'clean': {'text': 'graph state updates'}}
Update: {'count': {'count': 3}}
Final (separate run): {'text': 'graph state updates', 'count': 3}
```

The final print deliberately invokes a second independent execution. In a
workflow with writes or model calls, that would repeat work and potentially
incur effects or cost. Native Python would explicitly log after each update;
the graph runtime provides these events around scheduled node executions.

Exercise: change the stream mode to `"values"` and explain why the event shapes
differ. Then restore it and add a third node yourself.

Assessment: does streaming avoid execution? Does an update event contain every
state key? Why does this script execute its two nodes twice?

## LangChain and LangGraph in this project

| Need | Abstraction |
| --- | --- |
| Model/provider interface, prompts, tools, messages | LangChain |
| Straight Runnable composition and parallel data transformation | LCEL |
| Ready-made model/tool agent loop | LangChain `create_agent`, built on LangGraph |
| Explicit state, routes, cycles and resumable workflow control | LangGraph |

A LangGraph node can call a native Python function, an LCEL chain, a model, or
another graph. LangGraph does not require an LLM and a graph alone is not an
agent. Day 11 will make the tool loop explicit after these fundamentals are
understood.

## Official references

- [Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [StateGraph reference](https://reference.langchain.com/python/langgraph/graphs/#langgraph.graph.state.StateGraph)
- [Streaming](https://docs.langchain.com/oss/python/langgraph/streaming)

Stop after each exercise and discuss the questions. Day 10 is prepared, not
recorded as learner-completed.
