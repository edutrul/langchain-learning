# LangSmith and production — Days 13–14

New consolidation unit: [Day 15 — application architecture](day-15/README.md)
separates graph execution from offline evaluation, release decisions and online
monitoring. Its defaults remain local even when an existing root `.env` enables
tracing for Day 14 script 08.

This is the canonical LangSmith lesson directory. It contains the completed
examples previously stored under `05-langsmith-production`; the original
empty Day 13–14 placeholders have been replaced with these actual lessons.

Problem: a workflow can complete while giving a poor answer, using the wrong
source, or recovering from a failed tool invisibly. You need execution evidence
to debug it and repeatable evaluations to decide whether a change is better.

These lessons implement the final two learning units at your explicit request.
They are prepared materials, not confirmation that earlier lessons or these
exercises are understood. Read one numbered script and complete its exercise
before moving on. The [CHANIN capstone](../06-capstone-chanin/README.md) is available for later study.

| Unit | Runnable examples | Focus |
| --- | --- | --- |
| [Day 13](day-13/README.md) | 5 | Run hierarchy, agent/tool inspection, usage/latency/cost, privacy, optional hosted trace |
| [Day 14](day-14/README.md) | 7 | Dataset, SDK evaluator, evidence metrics, local judge, regression gate, monitoring, optional hosted experiment |

```text
Day 13: request -> run tree -> inspect failures, timing and usage
Day 14: dataset -> application -> evaluators -> compare -> release decision
                                             |
production: sanitized events -> monitoring -> review failures -> regression cases
```

## Run locally

Use the existing virtual environment from the repository root:

```bash
rtk proxy .venv/bin/python 05-langsmith/day-13/01_trace_hierarchy.py
rtk proxy .venv/bin/python 05-langsmith/day-14/01_dataset_and_expected_outputs.py
rtk proxy .venv/bin/python -m unittest discover -s tests -v
```

The default examples require no service, API key, account, Docker or PostgreSQL.
LangSmith 0.16.6 was already installed; it is now a direct pinned dependency.
There is no package installation or framework upgrade needed in this checkout.
Standard-library regression tests cover local behavior, including no-network
execution. Each numbered file can run directly; Day 14 imports two small sibling
helpers, `lab_data.py` and `evaluators.py`, and reads the committed synthetic JSON
dataset. It does not require running another lesson first.

Two optional `--ollama` modes use the already installed `gemma3:4b` for real usage
metadata and local judging. They need the local Ollama server and make no paid
provider calls. Their outputs and timings can vary.

## Cloud boundary

Every script disables environment-driven cloud tracing. Day 13 uses the SDK's
local run trees or an explicit local callback collector. Local traces live in RAM;
they are not a LangSmith server, web dashboard, or persistent tracing backend.

The two hosted examples default to printing a plan and creating no client.
Their `--upload` branches are implemented for a later approved cloud session:
they create synthetic hosted traces or a dataset and experiment. These branches
are not run during preparation. Don't enable them until cloud use is approved.
No API key, cloud account, project or deployment is created by the default path.
The daily guides explain the exact hosted steps and their verification limits.

## Production architecture

The final section of [Day 14](day-14/README.md#production-architecture) connects
the examples to an architecture with authenticated requests, scoped tools,
checkpoints, bounded execution, evaluation gates, observability, monitoring and
rollback. It is a design exercise; these scripts do not deploy a production app.

References: [LangSmith evaluation](https://docs.langchain.com/langsmith/evaluation),
[tracing control](https://docs.langchain.com/langsmith/trace-without-env-vars).

## Observed verification

- All 12 numbered entrypoints passed in their default modes with network and
  upload methods blocked. Both hosted scripts stayed in plan mode.
- The full repository suite passed 51 tests, including 16 new checks for this phase.
- Real local Ollama usage and structured judge modes both ran successfully;
  the daily guides label their observed outputs as variable.
- The intentionally regressed candidate failed the release gate with exit code 1.
- Dependency compatibility passed, pins matched the existing environment/lock,
  and all 185 local Markdown links resolved.

Hosted uploads and the LangSmith web interface have not been exercised. Learner
completion remains pending confirmation.
