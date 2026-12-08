# Day 13 — Observability and debugging

Problem: a final answer hides what happened on the way to that answer. You need
to distinguish model calls, tool requests, results, failures and timing. This
unit uses LangSmith's SDK data structures without enabling cloud tracing.
Study one script at a time after reviewing the earlier agent and graph units.

## 1. Trace, run and hierarchy

Run [01_trace_hierarchy.py](01_trace_hierarchy.py):

```bash
rtk proxy .venv/bin/python 05-langsmith-production/day-13/01_trace_hierarchy.py
```

Native Python would assign a request ID, record start/end times around each
function, and attach parent IDs to log events. LangSmith represents the resulting
execution as related runs. A **run** is one recorded operation. A **trace** is the
tree of related runs belonging to one top-level execution. A child operation has
its own run ID while sharing the trace ID with its parent.

```text
support-workflow (root chain run; one trace)
    +-- lookup-guide (tool run)
    +-- format-answer (chain run)
```

| Component | Input | Output |
| --- | --- | --- |
| `lookup` | Product string | Synthetic document dictionary |
| `format_answer` | Document dictionary | Answer and source ID dictionary |
| `@traceable` | Python function plus recording options | Callable with run instrumentation |
| `trace(...)` | Name, safe inputs, tags and metadata | Context manager exposing a `RunTree` |
| `root.end(outputs=...)` | Final output dictionary | Marks output/end time on the run |
| `tracing_context(enabled="local", ...)` | SDK context options | In-memory SDK tracing scope |
| `root.child_runs` | Recorded root | List of child `RunTree` objects |

The SDK instruments entry, exit, output and exception handling. Nested decorated
calls inherit the current parent, so the relationships follow actual execution.
Here the two child functions are called sequentially inside one root context.
`run_type="tool"` classifies an operation; it does not itself turn a function
into a LangChain agent tool or grant permission to execute it.

The explicit client uses a loopback placeholder, a nonsecret placeholder key,
`auto_batch_tracing=False`, and supplied `LangSmithInfo()`. The supplied info
avoids automatic server-info discovery; local mode avoids posting run data.
`closing(...)` calls `client.close()` afterward. This is not a connection to a
local LangSmith server. Never call `post()` or `patch()` in these offline lessons.
The tests reject attempted network access and verify no run-upload calls occur.

Observed answer: `Alpha: choose Export, then CSV.` Both children print
`same trace: True` and `correct parent: True`; the root has an end time. IDs and
timestamps vary. Tags such as `day-13` identify a category, while metadata such
as `fixture_version=v1` provides a structured attribute for later comparisons.

Exercise: add a second formatting function under `format_answer` and inspect
the resulting extra nesting. Assessment: which identifier groups a trace? Why
are the two original child runs siblings? Does decorating a function execute it?

## 2. Inspect an agent and a recovered tool failure

Problem: successful graph completion can conceal a failed intermediate tool.
Run [02_agent_inspection.py](02_agent_inspection.py):

```bash
rtk proxy .venv/bin/python 05-langsmith-production/day-13/02_agent_inspection.py
```

```text
graph -> model fixture -> requested lookup -> model fixture -> END
              |                  |
       local callback events     +-> tool success OR ValueError
              |                              |
       RunCollectorCallbackHandler <- ToolNode converts error to ToolMessage
```

| Component | Input | Output |
| --- | --- | --- |
| `lookup` | `product: str` | Guide string, or `ValueError` for unsupported product |
| Scripted chat model | Message history | Authored tool-call AI message, then final AI message |
| `ToolNode(..., handle_tool_errors=True)` | Pending tool call | Success/error `ToolMessage` |
| Collector callback | Runtime start/end/error events | Root run with nested child runs |
| `walk` | Root run | Iterator over root and all descendants |
| `run_demo` | Synthetic product name | Final state and captured root run |

The graph's core model/tool cycle is the same pattern as Day 11. The explicit
callback records execution locally while `tracing_context(enabled=False)` keeps
automatic hosted LangChain tracing off. We use the collector for framework runs
rather than assuming SDK local-mode settings replace every framework callback.
Native Python would wrap the model and tool calls with event recording manually.

Both cases perform two model fixture calls and one tool call. `alpha` yields a
successful tool run and `ToolMessage.status == "success"`. `unknown` yields a
failed tool run and `ToolMessage.status == "error"`, with call ID `help1`.
The error is converted into a tool reply, allowing the model node to continue.
The root therefore prints `Root failed: False` in both cases. That means the
workflow completed; it does not establish answer quality or user satisfaction.
The final text is authored neutral fixture wording, not model recovery reasoning.

To debug a real agent, start at the failed child, inspect its approved inputs
and error, match its tool-call ID, then examine the following model response.
Root-level error rate alone misses handled failures. Do not log private tool
arguments or full exception text indiscriminately.

Exercise: add another unsupported product fixture and count failed **tool** runs
separately from failed **root** runs. Assessment: why can a child fail while the
root succeeds? Does this fixture prove an LLM can choose the right recovery?

## 3. Tokens, latency and cost are different measurements

Problem: a timing number does not tell you token usage or what you paid. Run
[03_usage_latency_cost.py](03_usage_latency_cost.py):

```bash
rtk proxy .venv/bin/python 05-langsmith-production/day-13/03_usage_latency_cost.py
```

| Component | Input | Output |
| --- | --- | --- |
| `perf_counter` | Two timing samples | Monotonic elapsed seconds, converted to milliseconds |
| `AIMessage.usage_metadata` | Model response | Token counts, or `None` |
| `usage_summary` | AIMessage and optional USD-per-million rates | Counts plus optional Decimal cost estimate |
| `--ollama` path | Synthetic arithmetic prompt | Real local `AIMessage` |

The default authored message reports 100 input tokens, 20 output tokens and
120 total tokens. Missing usage returns `None`, preserving the distinction from
zero tokens. Token counts are provider reports, not lengths of Python strings.
Never add a parent's aggregate usage and the same child's usage again.

With explicitly fictional rates of USD 1 per million input tokens and USD 2 per
million output tokens, the script shows:

```text
(100 * 1 + 20 * 2) / 1,000,000 = 0.00014 USD
```

These are invented teaching rates, not current pricing or an actual charge.
With no rates supplied, estimated cost remains `None`. Ollama has no per-token
provider invoice in this lab, but local hardware and electricity still have a
cost; zero provider billing is not a total operating-cost estimate.

The elapsed number covers the measured code block. In local-model mode this
includes request overhead and possibly loading or queuing; it is not purely
model decode time or time to first token. No streaming first-token measurement
is implemented here. Default fixture timings mostly measure Python overhead.

Optional real local call, using an already installed model:

```bash
rtk proxy .venv/bin/python 05-langsmith-production/day-13/03_usage_latency_cost.py --ollama
```

`OLLAMA_MODEL` can select another already installed chat model. No model is
downloaded. Counts and times vary; the script prints actual returned metadata.
Native Python would read the response fields and apply the same arithmetic;
LangSmith's hosted tooling can aggregate such records after cloud approval.

Observed local `gemma3:4b` call: 18 input tokens plus 19 output tokens gave 37
total tokens; the measured block took about 2508 ms. Cost remained `None` because
no billing rate was supplied. These values describe one run, not a benchmark.

Exercise: calculate the fictional estimate for 200 input tokens and 50 output
tokens before running your change. Assessment: why is unavailable usage `None`?
Why can't you infer the real dollar cost from token count alone?

## 4. Trace privacy at each boundary

Problem: application inputs may contain fields you do not want in observability
records. Run [04_trace_privacy.py](04_trace_privacy.py):

```bash
rtk proxy .venv/bin/python 05-langsmith-production/day-13/04_trace_privacy.py
```

```text
request {product, email, notes} -> actual function -> full internal result
             |                                          |
        safe_inputs                                safe_outputs
             |                                          |
     trace {product}                              trace {status}
```

| Component | Input | Output |
| --- | --- | --- |
| `safe_inputs` | Decorator's argument-name dictionary | Allowlisted product dictionary |
| `respond` | Full synthetic request dictionary | Actual status and recipient-bearing message |
| `safe_outputs` | Actual return dictionary | Recorded status only |
| SDK trace root | Explicit safe fixture label | Recorded safe status |

The input processor sees `{"request": request}` because the function argument
is named `request`. Processors return fresh dictionaries and do not mutate the
application request or returned value. The actual function still receives the
full request. The trace records only product and status, while the caller still
receives the full internal result.

Observed: actual result contains the synthetic recipient; recorded child inputs
are `{'product': 'Alpha'}`, outputs are `{'status': 'ready'}`. The root never gets
the unfiltered payload. This tests one field allowlist on successful operations.
It is not comprehensive data-loss prevention: metadata, exceptions, attachments,
other child spans and separate application logs need their own policies. Don't
assume sanitizing a parent automatically sanitizes a child. For requests that
must never be recorded, turn tracing off rather than relying on masking.

Native Python would apply an allowlist before writing each log entry. The
decorator places that transformation at its recording boundary. Client-level
`hide_inputs` and `hide_outputs` are additional hosted controls; they are not
used as a replacement for safe application logging in this example.

Exercise: add a synthetic internal request ID and keep it out of all recorded
input/output fields. Assessment: does the processor change the actual response?
Could an exception containing the email bypass this success-path allowlist?

## 5. Hosted tracing, explicitly opt-in

Problem: in-memory run trees have no hosted viewer, persistent search or shared
dashboard. [05_hosted_trace_opt_in.py](05_hosted_trace_opt_in.py) prepares the
smallest actual hosted integration. Its default is safe to execute locally:

```bash
rtk proxy .venv/bin/python 05-langsmith-production/day-13/05_hosted_trace_opt_in.py
```

It prints a plan, creates no client and uploads nothing, even if API keys happen
to exist in the shell. The `--upload` branch is implemented but not executed in
this preparation. Use it only in a later cloud-approved session.

After approval: create/select your LangSmith workspace, obtain an API key through
the account's API-key settings, and supply `LANGSMITH_API_KEY` through a private
shell or secret manager. Never paste it into source or commit it. Select the
correct workspace endpoint with `LANGSMITH_ENDPOINT` if your account uses a
regional or self-hosted endpoint. The default is the public hosted endpoint.

```bash
# Only after cloud approval and securely supplying the API key:
rtk proxy .venv/bin/python 05-langsmith-production/day-13/05_hosted_trace_opt_in.py --upload
```

| Component | Input | Output |
| --- | --- | --- |
| Default CLI path | No arguments | Local plan text, zero network calls |
| `--upload` | Explicit flag and private API key | Hosted root trace plus one tool child |
| `Client` | Key and selected endpoint | SDK client; no model provider involved |
| `tracing_context(enabled=True)` | Explicit hosted client and project | Cloud recording during that block |

Only synthetic Alpha data is used. `auto_batch_tracing=False` avoids leaving
batched uploads pending; the client closes after synchronous tracing calls.
The script prints the root trace ID and project `langchain-learning-day13`.
In LangSmith, open that project's tracing view, locate that root ID, expand the
tool child and inspect inputs, outputs, timing, tags and fixture metadata.
Account layout and destination permissions can differ. Hosted authentication,
ingestion and UI behavior remain unverified until that approved run happens.
The example makes no paid model call, but hosted tracing still uses your
account's storage/usage allowance.

Exercise after approval: find the child run and explain its parent relationship
using IDs from the UI. Offline alternative: inspect the same relationship in
script 01. Assessment: why doesn't setting an API key authorize uploading private
requests? What exactly will this script send?

## Verification and references

The regression tests verify hierarchy, matched tool IDs, recovered errors,
usage arithmetic, allowlisted recording, default cloud refusal and offline
execution with network and upload methods blocked. Optional local-model runs
are separate observations, not deterministic CI expectations. No hosted run or
learner mastery is inferred from these checks.

- [Tracing context reference](https://reference.langchain.com/python/langsmith/run_helpers/tracing_context)
- [RunTree/local tracing configuration](https://reference.langchain.com/python/langsmith/run_trees/configure)
- [Local collector](https://reference.langchain.com/python/langchain-core/tracers/run_collector/RunCollectorCallbackHandler)
- [Privacy processors](https://docs.langchain.com/langsmith/mask-inputs-outputs)
- [Cost tracking](https://docs.langchain.com/langsmith/cost-tracking)
- [Programmatic tracing control](https://docs.langchain.com/langsmith/trace-without-env-vars)

Stop after each exercise and discuss the questions before moving on.
