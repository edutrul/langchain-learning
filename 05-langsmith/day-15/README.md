# Day 15 — Production-oriented AI application architecture

Start visually: [Architecture Atlas — Day 15](https://day15-support-architecture.hi-631e.chatgpt.site)
is a private top-to-bottom guide to the problem, module boundaries and request
flow. Try the wrong-product branch, checkpoint recovery, release thresholds
and delayed monitoring assessment. The [local version](visual-guide/dist/index.html)
also works without a server. Its animations explain the code; they do not run Python.

The guide's **Folder map** provides 47 file explanations across 12 responsibility
groups. Expand a folder and select a file to see its purpose, caller, concrete
example and what should stay outside that boundary.

Problem: one script can mix answering a user, uploading datasets, scoring answers
and deciding whether a release is safe. This mini capstone separates those jobs
while sharing one workflow runner.

The Alpha/Beta support domain is unchanged. No legal facts, client data or CHANIN
service is involved. This is an educational application with production-oriented
boundaries, not a deployed production system. Study one section at a time.

## 1. Start here

From the repository root:

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/main.py
~~~

Observed output (thread IDs vary):

~~~text
Answer: Choose Export, then CSV.
Citations: [{'source_id': 'alpha-guide', 'quote': 'Choose Export, then CSV.'}]
Status: answered
Thread: <unique UUID>
~~~

No service, API key, model, Docker or network is required. Local entry points
suppress cloud tracing even if a root .env enables it for Day 14.
Previous exercise implementations are preserved.

## 2. Structure and responsibilities

~~~text
day-15/
├── README.md
├── .env.example
├── main.py                 # Application execution only
├── offline.py              # Compare two local experiments
├── release_gate.py         # CI entry point and exit codes
├── online.py               # Async request + post-response evaluation demo
├── recovery.py             # Separate-process recovery demo
├── cloud.py                # Explicitly opt-in hosted experiments
├── thresholds.example.json
├── datasets/support-v1.json
├── support_app/            # Unique package prevents collisions across lessons
│   ├── config.py
│   ├── workflow/
│   │   ├── state.py
│   │   ├── graph.py
│   │   ├── runner.py
│   │   └── nodes/{retrieve,generate,validate,finalize}.py
│   ├── services/{retrieval,generation,judge}.py
│   ├── tools/lookup.py
│   ├── persistence/checkpointer.py
│   ├── evaluation/{evaluators,offline,online,release_gate}.py
│   └── observability/{tracing,monitoring,alerts}.py
└── tests/
    ├── common.py
    ├── test_nodes.py
    ├── test_graph.py
    ├── test_evaluators.py
    ├── test_release_gate.py
    └── test_monitoring.py
~~~

All package directories include __init__.py. The reference structure is nested
inside support_app so services/evaluation imports cannot collide with other lessons.

Services hold independently testable business rules, like ordinary PHP services.
Nodes adapt state to service arguments and return state updates. The graph holds
wiring. The runner owns request execution and persistence resources. Entry points
own the operating mode. There is no dependency injection framework or HTTP server.

The dataset is an unchanged copy of Day 14's six authored cases: four regression
and two holdout. Both configurations use all six and retain split labels.
The documentation/scoring rules are adapted into this package to avoid brittle
imports from a sibling lesson. These tiny public fixtures are a regression
contract, not an unbiased benchmark or proof of generalization.

## 3. The application flow

~~~mermaid
flowchart LR
    S([START]) --> R[01 Retrieve]
    R --> G[02 Generate]
    G --> V[03 Validate]
    V -->|supported| F[04 Finalize]
    V -->|unsupported| A[Mark abstention]
    A --> F
    F --> E([END])
~~~

Four primary nodes implement the workflow. One small fifth adapter records
rejection without erasing the candidate. Both paths finalize a response.
There is no retry or regeneration loop.

~~~text
question + product -> retrieve -> evidence + source IDs -> generate
                                                             |
                                                             v
                                           candidate + citations
                                                             |
                                                             v
                                  validate -> supported? -> finalize
                                                  |
                                                  no
                                                  |
                                                  v
                                           mark abstention -> finalize
~~~

Native Python would call services sequentially with ordinary variables.
StateGraph adds partial state updates, conditional edges and checkpoints while
the services remain usable independently.

| Component | Input | Output |
| --- | --- | --- |
| Settings dataclass | Configuration | Immutable generator/judge/model/storage settings |
| lookup_document | Question and product strings | Evidence dictionaries with ID, text, product and source URI |
| LangChain lookup tool | Dictionary matching its argument schema | Evidence list |
| Candidate model | Answer/citation values | Pydantic-validated Candidate and Citation objects |
| generate service | Question, evidence, backend settings | Candidate |
| validate service | Candidate, retrieved evidence, expected product | Verdict: supported, reason, metadata |
| judge_with_ollama | Candidate, evidence, model name | Model-produced Verdict |
| SupportState TypedDict | Initial question/product and partial updates | Serializable workflow state |
| retrieve node | State | evidence, retrieved_ids, tool update |
| generate node | State and runtime Settings | candidate dictionary update |
| validate node | State and runtime Settings | validation dictionary update |
| mark_abstention | Rejected state | decision update |
| finalize node | State | response and decision update |
| run_graph | Input dictionary and optional Settings | Response dictionary and unique thread_id |
| inspect_thread | SQLite path and thread ID | Saved values, pending nodes, checkpoint count |
| resume_graph | SQLite path, thread ID, Settings | Completed response |
| Offline evaluator | SDK Run and Example | Feedback scores, with N/A omitted from SDK numeric feedback |
| OnlineEvaluator | Delivered responses and request events | Later quality fields on those events |
| summarize / alerts | Request events / metric dictionary | Metric dictionary / alert descriptions |

Responses include answer/citations plus educational diagnostics: evidence,
candidate, validation, retrieval/tool labels and status. A real API should
project only its public response schema. Abstention is a completed request,
not an operational exception.

Pydantic proves structure, not truth. Deterministic validation requires canonical,
retrieved, correct-product citations, real quotes and exact extractive answer
equality. With no evidence, only exact abstention passes. This narrow contract
does not assess general paraphrases, semantic entailment or legal applicability.

### Tools versus traces

@tool creates a LangChain tool with a name, description, schema and invocation
interface. The retrieve node explicitly invokes it; no LLM selects tools here.

@traceable(run_type="tool") records a function as a tool-shaped run. It does
not create a LangChain tool, validate its arguments or make an agent call it.
Our actual LangChain tool already produces tool callbacks; decorating it again
would duplicate instrumentation. The root @traceable(name="support-graph")
and automatic graph/tool children expose meaningful timing, inputs, outputs
and exceptions without decorating every utility.

Local run trees live in memory. SQLite stores workflow state, not a local
LangSmith dashboard. Tests inspect root duration, outputs, errors and tool
descendants while network access is forbidden.

## 4. Configuration and optional models

config.py contains defaults. configured() loads the Day 15 private .env first,
then the root .env, without overriding exported variables. Existing private
files and keys are preserved. Cloud use requires an explicit CLI flag.

Verified installed versions before implementation:

| Package | Version |
| --- | --- |
| langchain | 1.5.2 |
| langgraph | 1.2.25 |
| langgraph-checkpoint-sqlite | 3.1.3 |
| langsmith | 0.16.6 |
| pydantic | 2.14.4 |
| langchain-ollama | 1.2.0 |
| python-dotenv | 1.2.4 |

No dependency was installed or upgraded for Day 15.

Optional generation uses SystemMessage/HumanMessage and
ChatOllama.with_structured_output(Candidate, method="json_schema").
Optional judging returns a Verdict through a separate structured prompt.
Deterministic validation runs first: the model may veto support, but cannot
override a failed evidence check. The model timeout is 120 seconds.

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/main.py --ollama
rtk proxy .venv/bin/python 05-langsmith/day-15/main.py --judge
rtk proxy .venv/bin/python 05-langsmith/day-15/main.py --ollama --judge
~~~

These require an existing local Ollama server and use gemma3:4b by default.
DAY15_MODEL changes the model; no download is performed. Expected output shape
matches the deterministic application, but wording/support decisions can vary.
Exact extractive validation can reject a useful paraphrase.
Live Ollama generation/judging was not run during this implementation.
The adapter test supplies an explicitly scripted candidate, not a real LLM result.

## 5. Separate execution, evaluation and monitoring

~~~mermaid
flowchart TB
    U[Application main.py] --> RUN[Shared run_graph]
    D[Versioned dataset] --> OFF[Offline evaluate]
    OFF --> RUN
    RUN --> GRAPH[Retrieve / Generate / Validate / Finalize]
    GRAPH --> DB[(SQLite checkpoints)]
    OFF --> REPORT[Comparison reports]
    REPORT --> GATE[Independent Release Gate]
    REQ[Async request handler] --> RUN
    RUN --> RESPONSE[Return response]
    RESPONSE --> Q[Enqueue quality job]
    Q --> WORKER[Managed evaluator worker]
    WORKER --> METRICS[Monitoring and alerts]
    RUN -. optional .-> CLOUD[LangSmith tracing]
~~~

main.py calls run_graph directly. Neither runner nor graph invokes evaluate().
Offline evaluation passes the same runner through a small closure supplying
Settings. The async request handler offloads synchronous SQLite/model operations
with asyncio.to_thread instead of blocking the event loop.

## 6. Offline experiments

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/offline.py
~~~

LangSmith evaluate runs both configurations with upload_results=False. The
local-only Client has server information supplied and sampling set to zero;
scoped local tracing also prevents child callbacks sending data. Tests forbid
HTTP, DNS and socket operations, including in worker threads. No hosted dataset
or experiment is created.

The installed SDK accepts upload_results as an alias for upload_runs and emits
a LangSmithBetaWarning about that parameter. This is the documented local
evaluation option in this installed version. No private SDK API or package
upgrade is used. Local run records remain available for scoring.

Observed means:

| Metric | Baseline | Regressed |
| --- | ---: | ---: |
| Exact Match | 1.0000 | 0.8333 |
| Retrieval Recall | 1.0000 | 1.0000 |
| Citation Accuracy | 1.0000 | 0.6667 |
| Extractive Groundedness | 1.0000 | 0.8333 |
| Source Set Match | 1.0000 | 0.8333 |
| Tool Selection | 1.0000 | 1.0000 |

The regression generates Alpha instructions for Beta. Validation rejects it,
so the user receives abstention. Offline accuracy still falls because the
reference expects the supported Beta answer. Safe abstention does not erase
lost answer quality.

Metrics score the delivered response; the rejected candidate/verdict remain in
diagnostics. Retrieval/citation metrics have three applicable cases. Exact answer,
grounding, source set and tool selection cover six. N/A remains None rather than
a perfect score.

Reports go under ignored .local/langgraph/day15-reports/. Each records outputs,
scores/errors, means, applicable/expected coverage, dataset SHA-256, generator,
judge and evaluator version. Comparison rejects different datasets or evaluator
configurations. These results use deterministic logic, not actual LLM reasoning.

Optional real local judging, with generation still deterministic:

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/offline.py --judge
~~~

Both experiments use the same judge model and rubric. The extra score does not
replace deterministic release criteria; judge reliability requires calibration.

## 7. Release Gate

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/release_gate.py
rtk proxy .venv/bin/python 05-langsmith/day-15/release_gate.py --candidate regressed
~~~

Verified: baseline exits 0. Regressed exits 1 and reports beta-export plus four
violated mean thresholds. Exit 1 is the expected regression demonstration.

Consume a report or change policy independently:

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/release_gate.py --report .local/langgraph/day15-reports/baseline.json
rtk proxy .venv/bin/python 05-langsmith/day-15/release_gate.py --thresholds 05-langsmith/day-15/thresholds.example.json
~~~

Defaults require all six metric means to equal 1.0, exact matches for beta-export
and unsupported-price, no execution/evaluator failures, and complete applicable
score coverage. These strict fixture thresholds need calibration for real data.

Illustrative GitHub Actions job; documentation only, no deployment/workflow installed:

~~~yaml
jobs:
  support-quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.14'
      - run: python -m pip install -r requirements.txt
      - run: python -m unittest discover -s 05-langsmith/day-15/tests -v
      - run: python 05-langsmith/day-15/release_gate.py
~~~

GitHub uses ordinary Python commands. RTK prefixes elsewhere are this Mac's
workspace convention. This job needs no LangSmith secrets or Ollama.

## 8. SQLite and durable generation

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/recovery.py
~~~

Observed:

~~~text
Expected failure: Controlled failure after generation
Pending nodes: ['generate']
Checkpoint count: 3
Recovered answer: Choose Export, then CSV.
Generation executions: 1
~~~

Three separate processes share one temporary database/thread. The first fails
after generate_candidate completes. The second inspects pending work. The third
resumes with graph.invoke(None, ...). The generate node restarts, but its
completed @task result is reused.

Generation is a meaningful durable boundary: real model requests can be expensive
and nondeterministic. The deterministic demo exercises that same boundary with
a journal proving only one execution; it does not claim a model was called.

Graph checkpoints completed nodes too. @task additionally preserves successful
work inside a node that later fails, before its state update is returned.
Task call order and replay-compatible code must remain stable.
This is not exactly-once external delivery: a crash after an external effect
but before checkpoint persistence can still require idempotency.

Application requests use unique UUID threads and persistent storage at
.local/langgraph/day15.sqlite. inspect_thread(db_path, thread_id) returns saved
state/history information. Normal input starts a new turn; resume_graph uses
None for pending work. Recovery settings stay unchanged except the failure switch.

The default demo deletes its temporary files. Manual start/inspect/resume phases
accept --db, --journal and --thread; use the same values for all three and a fresh
thread/journal for another demonstration. The journal's parent directory must
already exist; the default demo creates it.

SqliteSaver is synchronous. Async handlers offload the whole synchronous runner,
which owns a fresh connection. Native ainvoke would need AsyncSqliteSaver or
another async-compatible backend; duplicating the graph is unnecessary here.

## 9. Post-response evaluation and monitoring

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/online.py
~~~

The validate node is a pre-response guardrail. OnlineEvaluator independently
assesses the delivered response afterward. The handler enqueues with put_nowait
and returns without waiting for the judge. The worker offloads blocking
validation/model work with asyncio.to_thread; async syntax alone is insufficient.

The async context owns the worker and drains jobs before sending its shutdown
sentinel. When its bounded queue fills, evaluation is dropped and marked
unavailable, reducing coverage. Evaluator failures do not change request status.

The demo delivers four responses, including safe rejection of a regressed
candidate, and one controlled operational input failure. Observed after draining:

~~~text
requests: 5
error_rate: 0.2
quality_coverage: 1.0
grounding_pass_rate: 1.0
p95_latency_ms: 20.55 in one observed run (variable)
Alerts: ['error_rate: 0.200 violates max 0.1']
~~~

The rejected Beta answer is delivered as safe abstention, so online support
passes while offline exact match fails. Without reference answers, online support
does not determine whether abstention unnecessarily withheld a known answer.

| Metric | Definition |
| --- | --- |
| Error Rate | Failed requests / all requests |
| P95 Latency | Sort all request durations, including failures; index ceil(0.95 × N) − 1 |
| Quality Coverage | Assessed successful requests / all successful requests |
| Grounding Pass Rate | Grounded delivered responses / assessed successful requests |

Empty windows return requests=0 and None metrics. All-error windows have undefined
quality metrics. Unassessed successes have coverage 0 and grounding None.
A false quality result is an assessment, not an operational error.

AlertThresholds configures error/latency maxima and coverage/grounding minima.
Missing metrics produce unavailable notices; an empty window produces a
no-requests notice. Each request has one event whose quality fields are updated.

An in-process queue is educational and is lost on a crash. When loss is
unacceptable, use a durable queue/outbox, retries, deduplication, worker
supervision, sampling and an explicit backpressure policy. Shutdown draining
alone does not provide those guarantees.

## 10. Optional hosted tracing and comparison

Read private key/endpoint/project settings from .env; no secret is committed.
Opt into application traces:

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/main.py --cloud
~~~

Plan or explicitly enable hosted experiments:

~~~bash
rtk proxy .venv/bin/python 05-langsmith/day-15/cloud.py
rtk proxy .venv/bin/python 05-langsmith/day-15/cloud.py --cloud
~~~

The default cloud.py prints a plan only. With --cloud it uploads six synthetic
examples once, then creates baseline/regressed experiments against that same
dataset and scoring rules. Each invocation creates a fresh hosted dataset.
Evaluation traces belong to the experiment; main.py traces belong to the
configured tracing project. Hosted paths were not run during implementation.

## 11. Tests and verification

~~~bash
rtk proxy .venv/bin/python -m unittest discover -s 05-langsmith/day-15/tests -v
rtk proxy .venv/bin/python -m unittest discover -s tests -v
~~~

We retain the repository's unittest convention instead of adding pytest solely
for this unit. Tests cover services/nodes, invalid evidence, abstention,
conditional rejection, SDK metrics, comparison, coverage, gate exit codes,
monitoring denominators, overflow, evaluator errors, nonblocking return/draining,
thread isolation, local traces/errors and separate-process task recovery.

Day 15 local tests fail if HTTP, DNS or sockets are attempted. Model adapters are
scripted in tests. The original repository suite's local-default selection is
updated to exclude the previously learner-requested cloud-only Day 14 script 08;
no previous exercise implementation changed.

See [VERIFICATION.md](VERIFICATION.md) for final counts/results. Preparation is
not learner mastery.

## 12. Recommended study sequence

| Session | Read / run | Debugger breakpoint | Independent exercise / assessment |
| --- | --- | --- | --- |
| 1 | config, retrieval, lookup, main | retrieve: evidence | Change product to Beta. Why is lookup a tool but retrieval a service? |
| 2 | state, graph, four primary nodes | finalize: response | Trace each state update. Why can nodes return partial state? |
| 3 | generation and judge | validate_node: verdict | Try a real source ID with a wrong quote. Why is schema validity insufficient? |
| 4 | runner, persistence, recovery | generate_node: future.result() | Why does the node replay but the generation function not rerun? |
| 5 | evaluators and offline | offline: feedback, scores | Add an independently authored case. Explain N/A denominators. |
| 6 | release policy and thresholds | assess: violations | Relax one threshold. Why can a critical case still block release? |
| 7 | online queue and metrics | serve: event; worker: grounding | Create an unassessed event. How does coverage distinguish it from a failed answer? |
| 8 | optional models/cloud, then CHANIN | structured.invoke: messages | What evidence/configuration must remain fixed for a fair comparison? |

In PHP terms, services contain rules, nodes are adapters, and the runner is
application orchestration. Checkpoints store operational state; datasets store
trusted expectations. A trace/thread ID is not authorization.

Before CHANIN production work, address authentication, trusted ingestion and
source versioning, legal support beyond text matching, human review, privacy and
retention, checkpoint migrations/replay compatibility, durable jobs,
cancellation/timeouts, telemetry sampling, model versions and calibrated datasets.
This mini capstone neither implements those systems nor performs a deployment.

## Official references

- [StateGraph](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [Durable execution](https://docs.langchain.com/oss/python/langgraph/durable-execution)
- [Task API](https://reference.langchain.com/python/langgraph/func/task)
- [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [Local evaluation option](https://reference.langchain.com/python/langsmith/client/Client/evaluate)
- [Traceable](https://reference.langchain.com/python/langsmith/run_helpers/traceable)
- [Structured output](https://docs.langchain.com/oss/python/langchain/structured-output)
