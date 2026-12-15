# Verification — 2026-12-14

Executed with the existing PyCharm-selected Python 3.14 virtual environment.
No packages were installed or upgraded for Day 15. No hosted operations or
actual Ollama inference were performed. All results below concern synthetic data.

| Command under `05-langsmith/day-15/` | Actual result |
| --- | --- |
| `main.py` | Alpha CSV answer, real citation, answered status and unique thread UUID; exit 0 |
| `offline.py` | Six cases per configuration; baseline means all 1.0; regressed exact match 5/6, citation accuracy 2/3, groundedness 5/6, source match 5/6, retrieval recall/tool selection 1.0; exit 0 |
| `release_gate.py` | Approved, no failed cases; exit 0 |
| `release_gate.py --candidate regressed` | Rejected, beta-export plus four mean-threshold violations; expected exit 1 |
| `online.py` | Five requests, error rate 0.2, quality coverage 1.0, delivered-response grounding 1.0; error-rate alert; exit 0 |
| `recovery.py` | Separate start/inspect/resume processes; pending generate node; three saved checkpoints at inspection; recovered answer; generation executions 1; exit 0 |
| `cloud.py` | Plan only, no cloud operation; exit 0 |

Online P95 was 20.55 ms in the recorded run. Latency and UUIDs vary.

Automated checks:

- `rtk proxy .venv/bin/python -m unittest discover -s 05-langsmith/day-15/tests -v`
  — 33 tests passed. Local unit/integration operations forbid HTTP, DNS and
  socket connections. Tests include typed model-adapter fixtures, local root/tool
  traces, error recording, queue draining and separate-process SQLite recovery.
- `rtk proxy .venv/bin/python -m unittest discover -s tests -q`
  — 84 existing tests passed after narrowing the original local-default script
  selection to its original 12 scripts. Day 14 script 08 had previously been
  changed to always upload; its implementation was not changed for Day 15.
- Baseline and regressed report-consumption exit codes are tested separately.
- The dataset, reference answers and source scoring contracts reuse Day 14.

The installed LangSmith SDK emits a beta warning for its local upload-results
option. It still evaluates locally and the network-forbidden tests pass. This is
documented rather than hidden or resolved through an unrelated package upgrade.

Not established: actual Ollama output quality, hosted authentication/ingestion/UI,
production scalability, general support-domain quality, semantic entailment,
durable online job delivery, or learner mastery. The README describes these
boundaries and the corresponding CHANIN follow-up work.
