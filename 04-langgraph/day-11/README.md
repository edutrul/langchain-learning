# Day 11 — Advanced graph orchestration

Problem: a sequence with one branch is insufficient when independent workers
write to shared state, a workflow repeats, or work must be delegated dynamically.
Study these six scripts separately after understanding Day 10. All model
decisions in the final agent example are scripted fixtures; no inference runs.

## 1. Reducers and parallel branches

Run [01_reducers_and_parallel.py](01_reducers_and_parallel.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-11/01_reducers_and_parallel.py
```

```text
          /-> double --\
START ---<             >-- summarize -> END
          \-> square --/
           same super-step
```

Native Python calls both functions and concatenates the lists they return.
Graph execution schedules these independent nodes in one super-step and combines
their writes before scheduling the joining node. These tiny arithmetic functions
show the state mechanics, not a speed benchmark or guaranteed CPU parallelism.

| Component | Input | Output |
| --- | --- | --- |
| `double` | State with `number: int` | `{"results": ["double=..."]}` |
| `square` | Same starting state | `{"results": ["square=..."]}` |
| `operator.add` reducer | Existing list, incoming list | Concatenated list |
| `summarize` | State with both results | `{"summary": str}` |
| `.add_edge(["double", "square"], "summarize")` | Two source names, destination | Barrier waiting for both sources |

`Annotated[list[str], operator.add]` attaches reducer metadata to the `results`
field. Python still handles an ordinary list; LangGraph interprets the metadata
when merging channel updates. With `existing=[]`, updates `["double=8"]` and
`["square=16"]` produce two entries. Without a reducer, simultaneous writes to
one ordinary state key cause `InvalidUpdateError`; replacing one value would
lose work. Fields written by only one node can retain default replacement.

Each worker returns only its new list entry. Returning the entire accumulated
list to a concatenating reducer would duplicate previous entries. Addition of
lists is associative but order-sensitive; do not infer meaningful result order
from branch completion. The summary sorts explicitly. A join using the list of
source names expresses that both must finish. This matters especially if branch
lengths differ in a later exercise.

Observed summary: `double=8; square=16`, since `4 * 2 = 8` and `4 ** 2 = 16`.

Exercise: add an independent `cube` worker, update the barrier to wait for all
three nodes, and predict the result for `number=3`. Return only the new entry.
Assessment: what does `Annotated` add here? Why is a reducer necessary? Does
sharing a super-step mean one worker can read the other's new output?

## 2. Bounded cycles

Problem: repeated work needs both a success condition and a budget. Run
[02_bounded_loop.py](02_bounded_loop.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-11/02_bounded_loop.py
```

```text
START -> route -> increment --+
          ^                  |
          +------------------+
          |
          +-> done -> END     (target reached OR budget exhausted)
```

The native equivalent is a `while` loop using the same condition. `increment`
adds `1` to both `value` and `attempts`. The routing callback checks the updated
state after every iteration, and before the first iteration. Thus zero budget
does zero work, and an already-reached target exits immediately.

| Component | Input | Output |
| --- | --- | --- |
| `increment` | State with integer value and attempts | Updated integers |
| `route` | Value, target, attempts and max_attempts | `"increment"` or `"done"` |
| `done` | Final state | Status `"reached"` or `"budget_exhausted"` |
| `recursion_limit` | Integer in Runnable config | Runtime ceiling on graph steps |

Observed runs:

```text
Target: 3 Value: 3 Attempts: 3 Status: reached
Target: 20 Value: 4 Attempts: 4 Status: budget_exhausted
```

The explicit work budget is application logic; `recursion_limit=20` is a
separate framework guard. It counts graph super-steps, rather than seconds,
Python stack depth, or LLM calls. Hitting it raises `GraphRecursionError`; it
does not produce a successful answer. Increase it only for a justified workflow,
not to hide a missing termination condition.

Exercise: change the increment to `2` and predict both stopping outcomes before
running. Also test zero budget. Assessment: which condition handles an impossible
target? Why isn't a graph recursion ceiling an application deadline?

## 3. Update state and route using Command

Choose `add_conditional_edges` when a router only reads existing state to select
the next node: for example, read a previously saved `category="large"` and route
to extra review. The preceding node can still return ordinary state updates.
Choose `Command` when the same node should compute the category, save it and
select the destination: `amount=100` becomes `category="large"` and routes to
`large`, which reads that updated category. Both designs can implement this
workflow; `Command` keeps update and routing together. Conditional edges can
also select multiple destinations, so they are not restricted to one redirect.

Problem: one decision computes both a classification and the next node. A
separate routing function would need to repeat the decision or read its result.
Run [03_command_routing.py](03_command_routing.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-11/03_command_routing.py
```

```text
START -> classify -> Command(update={category: ...}, goto=...)
                          /                    \
                       small                  large
                         \                     /
                                  END
```

| Component | Input | Output |
| --- | --- | --- |
| `classify` | State with `amount: int` | `Command[Literal["small", "large"]]` |
| `Command.update` | Partial state dictionary | Writes category channel |
| `Command.goto` | Destination node name | Schedules selected node |
| `small` / `large` | State with updated category | Answer update |

Native Python would calculate `category`, update a dictionary, then dispatch a
function using that category. `Command` carries the two instructions together.
The receiving node sees the category update. The return annotation describes
possible destinations; it also helps render graph structure.

There is deliberately no fixed outgoing edge from `classify`. `Command` adds
dynamic scheduling; it does not cancel static edges. Adding a fixed outgoing
edge too could execute unintended extra work. Use conditional edges when only
control flow changes; use `Command` when a node returns control flow and state
updates together. `Command(resume=...)` has another role, covered on Day 12.

Observed: amount `20` gives `small: routine review`; `100` gives
`large: extra review`. The threshold is synthetic, not a real financial policy.

Exercise: add a `negative` branch rejecting negative amounts. Update the return
annotation and graph destinations. Assessment: is `Command` a node? Does its
`goto` erase any ordinary outgoing edges already registered?

## 4. Dynamic fan-out with Send

Problem: the number of tasks is known only when input arrives. A fixed branch
per item would require rebuilding the graph. Run
[04_send_map_reduce.py](04_send_map_reduce.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-11/04_send_map_reduce.py
```

```text
START -> dispatch [2, 3, 4]
           |      |      |
        Send(2) Send(3) Send(4)
           \      |      /
           square worker x3
                  |
         reducer concatenates rows -> combine -> END
```

| Component | Input | Output |
| --- | --- | --- |
| `dispatch` | State with `numbers: list[int]` | `list[Send]`, or `"combine"` for empty input |
| `Send` | Worker node name and argument dictionary | One scheduled worker invocation |
| `square` | `WorkerState` containing one `number` | One-element `results` update |
| Results reducer | Existing rows plus each worker's rows | Combined list of dictionaries |
| `combine` | Parent state with combined rows | `{"total": int}` |

Each `Send` supplies a distinct worker input; the worker does not receive the
entire parent's `numbers` field. Three invocations of the same node produce
three writes, merged by `operator.add`. With this one-step fan-out, `combine`
runs after the worker super-step with all three rows. Parent `numbers` remains
available there. Sort rows for presentation; don't use their arrival order as
an identity. Duplicates intentionally produce multiple worker results.

Native Python is `[n ** 2 for n in numbers]` followed by `sum(...)`. Observed
arithmetic: `2 ** 2 + 3 ** 2 + 4 ** 2 = 4 + 9 + 16 = 29`. Empty input routes
directly to `combine` and gives zero, with an empty results list.

Exercise: replace squaring with computing string lengths and preserve the
original string in every result row. Test repeated strings and empty input.
Assessment: how does `Send` differ from returning a destination string? Why must
this graph's `results` channel have a reducer?

## 5. Subgraphs and a supervisor-shaped workflow

Problem: a specialist's internal steps should be reusable without exposing all
its state keys to the parent. Run
[05_subgraphs_and_supervisor.py](05_subgraphs_and_supervisor.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-11/05_subgraphs_and_supervisor.py
```

```text
parent: START -> routing callback -> delegate ------------> END
                    \                  |
                     -> fallback       +-> child: clean -> lookup
                                              |
                        parent.answer <- child.reply
```

| Component | Input | Output |
| --- | --- | --- |
| Parent `route` | `ParentState.question: str` | `"specialist"` or `"fallback"` |
| `delegate` wrapper | Parent state | `{"answer": str}` |
| Child `clean` | `SpecialistState.raw: str` | `{"cleaned": str}` |
| Child `lookup` | State with cleaned question | `{"reply": str}` |
| `specialist.invoke` | `{"raw": question}` | Child state including raw, cleaned, reply |

The wrapper maps `question -> raw` before the child call, then `reply -> answer`
afterward. Private child keys do not appear in the parent's returned schema.
When parent and child intentionally share channels, you can instead register a
compiled child directly with `add_node`; that is a different interface choice.
Native Python would call a helper that performs cleaning and lookup and returns
only the reply.

For `"  EXPORT Alpha  "`, the child produces `"export alpha"` and the parent
answer is `"Alpha export guide for: export alpha"`. `"Billing?"` returns
`"No specialist is registered for this topic."` The parent result never contains
`cleaned` or `raw`.

This illustrates the delegation boundary of a supervisor architecture. The
supervisor's route is a fixed keyword rule, and the specialist is deterministic.
An LLM supervisor would choose a registered worker, validate that destination,
provide scoped input and enforce work budgets. Workers may be graphs or
`create_agent` instances. Adding agents also adds model errors, latency and
permission concerns; this fixture does not claim autonomous multi-agent ability.
With checkpointed parents, subgraph persistence needs an explicit design:
default per-invocation state differs from deliberately retained per-thread state.

Exercise: add a billing specialist with its own schema and a second wrapper.
Assessment: where is the schema translation? When could a compiled child be
registered directly? Does a child schema boundary authenticate a caller?

## 6. Explicit graph agent architecture

Problem: after seeing `create_agent`, you should be able to explain its central
model/tool cycle with graph primitives. Run
[06_graph_agent.py](06_graph_agent.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-11/06_graph_agent.py
```

```text
START -> model -- no tool calls --> END
           |
       tool calls
           |
        ToolNode -> ToolMessages -> model
```

| Component | Input | Output |
| --- | --- | --- |
| `MessagesState` | State schema | `messages` channel using `add_messages` |
| `call_model` | Accumulated message state | Update with one `AIMessage` |
| `tools_condition` | State whose final message is AI output | `"tools"` or `END` |
| `ToolNode([add])` | AI tool-call requests in state | Matching `ToolMessage` updates |
| `add` | Integer arguments `a`, `b` | Their integer sum |

`add_messages` generally appends messages and can replace an existing message
with the same ID. It is not identical to blindly concatenating lists. The first
scripted response asks for `add(7, 8)` with ID `sum1`; `ToolNode` executes the
registered function and creates a result message with that `tool_call_id`.
The second scripted response is a final answer with no tool calls, so routing
ends. The final message types are `human, ai, tool, ai` and the tool content is
the string `"15"`.

This reuses the manually implemented Day 7 dispatch loop, now expressed as
nodes and edges. Day 8's `create_agent` packages a more complete agent runtime
and middleware around this core idea. The local scripted model's text and
arguments are authored fixtures; it never reasons over the question. Supplying
a real local model would require binding the registered tools to that model,
checking tool support, and keeping the existing execution limits. Do not assume
the fake-model fixture binds tools for you.

Exercise: create a scripted multiplication request and inspect the matching
`ToolMessage` before the final AI message. Then construct a repeating scripted
request and observe the recursion guard. Assessment: which component executes
Python? Why does the final model response need to lack tool requests? Where
would you enforce permissions around a real tool?

## Verify and pause

Run the deterministic regression suite from the repository root:

```bash
rtk proxy .venv/bin/python -m unittest discover -s tests -v
```

The suite checks joins, reducer conflicts, budget boundaries, both routing
branches, duplicate/empty fan-out, child schema isolation and tool-call IDs.
Successful checks establish fixture behavior, not learner mastery or production
agent safety. Discuss each exercise before proceeding to Day 12.

## Official references

- [Graph API: reducers, super-steps, Send and Command](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [Subgraphs and persistence modes](https://docs.langchain.com/oss/python/langgraph/use-subgraphs)
- [Workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
- [ToolNode reference](https://reference.langchain.com/python/langgraph/agents/#langgraph.prebuilt.tool_node.ToolNode)
