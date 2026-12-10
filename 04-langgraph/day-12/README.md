# Day 12 — Persistence and human-in-the-loop

Problem: a completed invocation's local dictionary is insufficient when another
turn must remember earlier messages, a person must approve an action later, or
a process fails midway. Checkpointers preserve execution state; stores hold
application-defined information across threads. Study one example at a time.

No real account, ticket service or model is connected. All data is synthetic.
Only the final example writes a local SQLite checkpoint database. The earlier
examples retain data only while their Python process and objects remain alive.

## 1. Checkpointers, thread IDs and short-term memory

Run [01_thread_memory.py](01_thread_memory.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-12/01_thread_memory.py
```

```text
new messages + thread_id
            |
    load previous checkpoint
            |
 merge messages -> reply -> save checkpoint
            |
       get_state / get_state_history
```

| Component | Input | Output |
| --- | --- | --- |
| `InMemorySaver` | Runtime checkpoint writes | RAM-backed saved state |
| `reply` | `MessagesState` | Update with one `AIMessage` counting human turns |
| `graph.invoke` | New messages and thread config | Accumulated message state |
| `get_state(config)` | Thread selection | `StateSnapshot` |
| `snapshot.values` | Snapshot field lookup | Saved state dictionary |
| `snapshot.next` | Snapshot field lookup | Tuple of scheduled node names |
| `get_state_history` | Thread selection | Iterator of snapshots, newest first |

`compile(checkpointer=...)` connects the runtime to a saver. The
`config={"configurable": {"thread_id": "alpha"}}` argument identifies which
execution history to load. `MessagesState` merges new messages with the saved
ones using its message reducer. Pass only the new message for a new turn;
resending history with fresh IDs can duplicate it. Identical message IDs can
instead replace earlier messages.

Native Python would maintain `histories[thread_id]`, append the input and reply,
and explicitly serialize history. LangGraph records not only messages but also
execution metadata and pending work. Checkpoints are created around super-steps,
not just once at the end of an invocation. A checkpoint ID identifies one saved
snapshot within a thread; it is different from the thread ID.

Observed: Alpha's replies count `1`, then `2`; Beta's reply counts `1`. Alpha
has four messages, `snapshot.next == ()` after completion, a nonempty checkpoint
ID, and six history snapshots in the verified version. Generated checkpoint
IDs vary; don't hard-code them or depend on an exact history count across
framework versions.

A thread ID selects state; it does not authenticate ownership. Your application
must enforce which user may read or resume a thread. `InMemorySaver` does not
survive a process restart. Short-term here describes thread scope, not a
guarantee that data expires after a certain duration.

Exercise: add a third Alpha turn and inspect the counts for both threads.
Compare `get_state` with the first item from `get_state_history`. Assessment:
what identifies a thread versus a checkpoint? Why does Beta not inherit Alpha's
messages? What disappears when this script exits?

## 2. Stores and cross-thread memory

Problem: a user's preference should be accessible from multiple conversation
threads, without copying it into every thread's checkpoint. Run
[02_cross_thread_store.py](02_cross_thread_store.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-12/02_cross_thread_store.py
```

```text
trusted UserContext(user_id) -> namespace ("preferences", user_id)
                                          |
thread one -> answer -> store.get(namespace, "style")
thread two -> answer -> same user preference
thread three / other user -> different namespace -> default style
```

| Component | Input | Output |
| --- | --- | --- |
| `store.put` | Namespace tuple, key string, JSON-like dictionary | `None`, saves item |
| `store.get` | Namespace tuple and key | Item with `.value`, or `None` |
| `UserContext` | Application-supplied `user_id: str` | Runtime context dataclass |
| `answer` | State and `Runtime[UserContext]` | Formatted answer update |
| `runtime.store` | Runtime dependency lookup | The store supplied at compilation |

The native equivalent is `preferences[user_id]["style"]`. LangGraph injects
the configured store into the node runtime; context provides the caller key.
The same `learner` namespace returns `concise` on threads `one` and `two`.
User `other` has no item and receives `default`. There is no vector index or
semantic memory retrieval in this example.

This teaches the scope of long-term memory: data outside an individual thread.
`InMemoryStore` is still RAM-only. Durable long-term memory requires a persistent
store backend; the SQLite checkpointer in section 4 persists graph checkpoints,
not this store. Don't treat the two interfaces as interchangeable. Namespaces
help organize isolation; the application must derive trusted context from its
identity layer rather than accepting an arbitrary user ID from a model.

Exercise: write a second preference for `other` and verify it across two new
threads. Assessment: why can the same preference be read under different thread
IDs? Does compiling with a checkpointer make `InMemoryStore` durable?

## 3. Interrupt, inspect and resume after a decision

Problem: a workflow must return control to a reviewer before executing an
action. Run [03_interrupt_and_resume.py](03_interrupt_and_resume.py):

```bash
rtk proxy .venv/bin/python 04-langgraph/day-12/03_interrupt_and_resume.py
rtk proxy .venv/bin/python 04-langgraph/day-12/03_interrupt_and_resume.py --decision approve
```

```text
START -> review -> interrupt(payload) -> checkpoint and return control
                    |
             inspect pending action; writes=[]
                    |
     invoke(Command(resume=decision), SAME thread)
                    |
            review restarts from beginning
                    |
       interrupt returns supplied decision
                 /       \
              write     reject
                \         /
                    END
```

| Component | Input | Output |
| --- | --- | --- |
| `interrupt` on first entry | JSON-serializable action description | Suspends node, surfaces interrupt to caller |
| Paused invocation | Initial state and thread config | State with `__interrupt__` objects |
| Interrupt `.value` | Interrupt attribute lookup | Action payload dictionary |
| `Command(resume=...)` | `"approve"` or `"reject"` | Resume instruction to graph |
| `interrupt` during resumed node | Saved resume value | Decision string |
| `review` | State after decision | `Command` routing to write or reject |
| `write` / `reject` | State | Status update; only write appends to the simulated list |

This default `.invoke` result exposes `paused["__interrupt__"][0].value`.
Other streaming interfaces expose interrupts differently; this lesson keeps one
consistent invocation contract. The paused snapshot lists `("review",)` as
pending. Resume uses the same compiled graph/saver and the same thread.

The node starts again from its beginning, rather than resuming a suspended
Python stack. A diagnostic `visits.append(...)` therefore runs twice. The
second call to `interrupt` returns the supplied decision. Put irreversible
actions after the review boundary, preferably in a separate node, and make
replayable effects idempotent. Don't catch interrupt control flow with a broad
`try/except`, change the order of interrupt calls, or put unserializable objects
in its payload.

The example validates the resume value before routing; an unknown value raises
`ValueError` and writes nothing. Native Python would explicitly save a pending
request, return to the caller, and later dispatch based on a verified decision.
LangGraph preserves where the workflow should continue.

Observed default: writes are empty both before and after rejection, status
`rejected`, two review entries. Approval starts with zero writes and ends with
one `Synthetic CSV issue`, status `created`, two review entries. Both modes are
automated demonstrations: the CLI argument supplies a fixture decision, not a
live human UI. A deployed app must obtain that decision from an authorized
reviewer. Day 9's agent middleware applies this same pause/resume capability to
an agent's tool request.

Exercise: include a synthetic priority in the review payload and print it before
supplying the decision. Test an invalid resume value in your own short driver.
Assessment: why does `review` execute twice? Why must resume select the same
thread? Does a pending action mean it has already executed?

## 4. SQLite, process restart and durable execution

Problem: RAM-backed checkpoints disappear when the process exits. Also, a failed
node may repeat previously completed work when restarted. Run
[04_sqlite_recovery.py](04_sqlite_recovery.py) using PyCharm's Run button or
without arguments:

```bash
rtk proxy .venv/bin/python 04-langgraph/day-12/04_sqlite_recovery.py
```

This defaults to `demo`: it launches `start`, `inspect` and `resume` in separate
Python processes using the same temporary SQLite database and thread. The
temporary database is removed afterward, so pressing Run again starts fresh.
The demo still demonstrates recovery across actual process exits.

For manual inspection with a retained database, run the individual modes:

```bash
rtk proxy .venv/bin/python 04-langgraph/day-12/04_sqlite_recovery.py start
rtk proxy .venv/bin/python 04-langgraph/day-12/04_sqlite_recovery.py inspect
rtk proxy .venv/bin/python 04-langgraph/day-12/04_sqlite_recovery.py resume
```

All commands must use the same working directory, database and thread. Defaults
are `.local/langgraph/recovery.sqlite` and `recovery-demo`. To repeat without
overwriting a completed thread, add `--thread second-demo` to all three commands.
Use `--db /absolute/path/demo.sqlite` to choose another database. The script
refuses to start over an existing thread or resume a thread without failed work.

```text
process A: draft -> checkpoint -> finish -> receipt task completes -> failure
                                    |              |
                                 SQLite saves state and task result
                                                   |
process B: load SAME database/thread -> finish restarts
                                          |
                                 reuse receipt task result -> END
```

| Component | Input | Output |
| --- | --- | --- |
| `SqliteSaver.from_conn_string` | Local database path | Context-managed checkpointer |
| `draft` | State with text | Uppercase stripped draft update |
| `prepare_receipt` (`@task`) | Draft string | Task future; `.result()` yields receipt string |
| `finish` | Draft state and `Runtime[RecoveryContext]` | Receipt update, or intentional `RuntimeError` |
| `RecoveryContext.fail` | Application-controlled boolean | Injects a failure for the first process only |
| `invoke(None, config, ...)` | Existing failed thread selection | Resumes pending execution |
| `durability="sync"` | Runtime option | Synchronously saves checkpoints before next step |

The SQLite saver is a separate small package, pinned in `requirements.txt`.
Its context manager keeps the connection open while the graph runs and closes
it afterward. Rebuilding the same graph in process B with the same database and
thread loads saved execution. No daemon or cloud deployment is necessary.
The graph topology and node/task definitions remain stable across these runs.
Changing them while threads are paused requires a migration strategy.

`start` fails intentionally after a completed receipt task, then catches only
that expected failure so the demo exits cleanly. The failure is recorded in
checkpoint task metadata; `finish` remains pending. `inspect` reads saved state
without executing nodes. `resume` supplies `None` as graph input and context
with `fail=False`, so pending work continues. Runtime context is supplied anew
by the application; it is not the persisted workflow state.

Observed first command:

```text
Draft node executed
Receipt task executed
Expected failure: Simulated failure after receipt task
Pending nodes: ('finish',)
```

Observed inspect: saved text and draft `ALPHA EXPORT`, pending `('finish',)`.
Observed resume:

```text
Receipt: receipt:ALPHA EXPORT
Pending nodes: ()
```

Neither `Draft node executed` nor `Receipt task executed` appears during resume:
the completed draft node is checkpointed, and the successful task result is
reused even though its enclosing `finish` node restarts. A regression test
verifies this using actual separate Python processes and a temporary database.

Native Python would write phase markers and intermediate results to a database,
load them on restart, then decide which computation still needs to run.
LangGraph manages checkpoints, pending execution and persisted task results.
Wrapping a computation with `@task` makes its result an explicit replay boundary;
the task call returns a future, so `.result()` obtains its value before continuing.
Keep task execution ordering stable for replay. This example uses a deterministic
computation so no external resource changes.

Durable execution does not mean exactly-once external effects. A remote action
can succeed before its result is saved; retrying then could duplicate it. Real
writes require idempotency keys, transactional design, or reconciliation at the
effect boundary. `durability="sync"` strengthens checkpoint timing but does not
make a remote service and the checkpoint database one atomic transaction.
This test covers a controlled Python exception and normal process exit, not
abrupt power loss, concurrent processes or disk corruption.

Exercise: change the draft input using a new thread, run all three commands,
and explain why the receipt task prints once. Then remove `@task` in a disposable
copy and predict which computation repeats after failure. Assessment: why does
resume use `None`, while human review uses `Command(resume=...)`? What does
SQLite persist that `InMemorySaver` cannot retain after process exit?

## What each memory mechanism provides

| Mechanism | Scope | Survives process exit in these scripts? |
| --- | --- | --- |
| Plain state without checkpointer | One invocation | No |
| `InMemorySaver` plus thread ID | Graph thread | No |
| `InMemoryStore` plus namespace/key | Across graph threads | No |
| `SqliteSaver` plus database/thread | Graph state and execution checkpoints | Yes |
| Persistent store backend | Application-defined cross-thread records | Not configured in this lesson |

Run checks with `rtk proxy .venv/bin/python -m unittest discover -s tests -v`.
Preparation and passing tests do not record Day 12 mastery. Review the exercises
before proceeding. Cloud tracing remains disabled. [Days 13–14](../../05-langsmith/README.md)
are prepared separately; the CHANIN capstone remains pending.

## Official references

- [Persistence: checkpointers versus stores](https://docs.langchain.com/oss/python/langgraph/persistence)
- [Checkpointers and state inspection](https://docs.langchain.com/oss/python/langgraph/checkpointers)
- [Interrupt rules and resume](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Fault tolerance and replay](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)
- [SQLite saver reference](https://reference.langchain.com/python/langgraph.checkpoint.sqlite)
- [SQLite package](https://pypi.org/project/langgraph-checkpoint-sqlite/)
