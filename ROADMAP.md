# Complete 14-day roadmap

## PHASE 1 — LangChain fundamentals

### Day 1 — Core abstractions

Topics:

- What LangChain is and what problems it solves.
- LangChain package architecture.
- LangChain Core.
- Provider integrations.
- ChatModels.
- AIMessage, HumanMessage, SystemMessage and ToolMessage.
- ChatPromptTemplate.
- Runnable interface.
- RunnableLambda.
- RunnableSequence.
- LangChain Expression Language (LCEL).
- StrOutputParser.
- invoke(), batch() and stream().

Exercises:

- 01_chat_model.py
- 02_messages.py
- 03_prompt_template.py
- 04_runnables.py
- 05_pipeline.py

Expected outcome: understand and build a complete basic LangChain pipeline.

### Day 2 — Advanced composition and structured outputs

Topics:

- Pydantic fundamentals.
- Structured outputs.
- JSON Schema.
- Model-native structured output.
- Output validation.
- RunnableParallel.
- RunnablePassthrough.
- RunnablePassthrough.assign().
- RunnableBranch.
- Asynchronous execution.
- Input and output schemas.

Expected outcome: build parallel and conditional pipelines that return validated structured data.

### Day 3 — Reliability and execution

Topics:

- RunnableConfig.
- Runtime configuration.
- Callbacks.
- Tags and metadata.
- Retries.
- Fallbacks.
- Exception handling.
- Timeouts.
- Concurrency.
- Testing with mock or fake models.

Expected outcome: build a reliable and testable LLM pipeline.

## PHASE 2 — Advanced RAG integration

### Day 4 — LangChain retrieval abstractions

Topics:

- Document abstraction.
- Document loaders.
- Text splitter interfaces.
- Embedding interfaces.
- VectorStore interface.
- Retriever interface.
- Custom retrievers.
- Integration with existing Chonkie and pgvector implementations.

Do not repeat RAG theory. Focus on how LangChain represents and orchestrates these components.

Expected outcome: connect my existing retrieval implementation to LangChain.

### Day 5 — Hybrid retrieval

Topics:

- Integrating BM25 and semantic retrieval.
- Parallel retrieval.
- Custom RRF implementation.
- Metadata filtering.
- Reranking.
- Preserving the original user question.
- Formatting retrieved context.
- Source attribution.

Expected outcome: build a hybrid RAG pipeline using LCEL and custom retrieval components.

### Day 6 — Advanced RAG workflows

Topics:

- Query rewriting.
- Multi-query retrieval.
- Contextual compression.
- Parent-child retrieval.
- Context selection.
- Citation generation.
- Grounding validation.
- Retrieval evaluation.

Expected outcome: build a robust RAG application capable of returning source-backed responses.

## PHASE 3 — Agents and tool calling

### Day 7 — Tool calling fundamentals

Topics:

- What makes an application agentic.
- Deterministic pipelines versus agents.
- Tool definitions.
- The @tool decorator.
- Tool schemas.
- bind_tools().
- Tool calls in AIMessage.
- ToolMessage.
- Manual tool execution.
- The agent execution loop.

Implement the tool execution loop manually before introducing LangChain's higher-level agent abstraction.

Expected outcome: understand how an LLM requests a tool and how the application executes it.

### Day 8 — LangChain agents

Topics:

- Modern create_agent API.
- Agent state.
- Multiple tools.
- Tool selection.
- Iterative tool execution.
- Structured agent responses.
- Agent middleware.
- Dynamic prompts.

Expected outcome: build an agent that dynamically selects appropriate tools.

### Day 9 — Reliable agents and MCP

Topics:

- Tool error handling.
- Execution limits.
- Agent loop prevention.
- Tool permissions.
- Prompt injection prevention.
- Human approval.
- MCP client integration.
- Connecting external services.
- Testing tool execution.

Expected outcome: build a reliable agent that interacts with external tools safely.

## PHASE 4 — LangGraph

Prepared material: [LangGraph overview](04-langgraph/README.md). Preparation was
explicitly requested for this whole phase; learner completion is recorded only
after confirmation in [PROGRESS.md](PROGRESS.md).

| Roadmap topics | Executable lesson |
| --- | --- |
| LangChain versus LangGraph, StateGraph, TypedDict, state, nodes, edges, START/END, compile | [Day 10 guide](04-langgraph/day-10/README.md), [state and nodes](04-langgraph/day-10/01_state_and_nodes.py) |
| Conditional edges | [Conditional workflow](04-langgraph/day-10/02_conditional_edges.py) |
| Inspect execution updates | [Update streaming](04-langgraph/day-10/03_stream_updates.py) |
| State reducers and parallel execution | [Parallel branches and join](04-langgraph/day-11/01_reducers_and_parallel.py) |
| Conditional routing, cycles and loops | [Bounded loop](04-langgraph/day-11/02_bounded_loop.py) |
| Dynamic routing and Command | [Command routing](04-langgraph/day-11/03_command_routing.py) |
| Send | [Dynamic map/reduce](04-langgraph/day-11/04_send_map_reduce.py) |
| Subgraphs and supervisor patterns | [Schema boundaries and delegation fixture](04-langgraph/day-11/05_subgraphs_and_supervisor.py) |
| Agent architectures | [Explicit scripted model/tool graph](04-langgraph/day-11/06_graph_agent.py) |
| Checkpointers, thread IDs, short-term memory, state inspection | [Thread memory](04-langgraph/day-12/01_thread_memory.py) |
| Long-term memory and stores | [Cross-thread store interface](04-langgraph/day-12/02_cross_thread_store.py); RAM-backed demonstration, persistence limits explained |
| Interrupts, human approval and resuming workflows | [Interrupt and resume](04-langgraph/day-12/03_interrupt_and_resume.py) |
| Durable execution and process restart | [SQLite recovery and task replay](04-langgraph/day-12/04_sqlite_recovery.py) |

### Day 10 — Graph fundamentals

Topics:

- Differences between LangChain and LangGraph.
- Graph-based orchestration.
- StateGraph.
- TypedDict.
- State.
- Nodes.
- Edges.
- START and END.
- Graph compilation.
- Conditional edges.

Expected outcome: implement a simple deterministic graph and a conditional workflow.

### Day 11 — Advanced graph orchestration

Topics:

- State reducers.
- Conditional routing.
- Cycles and loops.
- Parallel execution.
- Dynamic routing.
- Command.
- Send.
- Subgraphs.
- Agent architectures.
- Supervisor patterns.

Expected outcome: build a graph that dynamically selects different processing paths.

### Day 12 — Persistence and human-in-the-loop

Topics:

- Checkpointers.
- Thread IDs.
- Short-term memory.
- Long-term memory.
- Stores.
- Interrupts.
- Human approval.
- Resuming interrupted workflows.
- Durable execution.
- State inspection.

Expected outcome: build a persistent agent that can be interrupted, inspected and resumed.

## PHASE 5 — LangSmith and production

Prepared material: [Days 13–14 overview](05-langsmith/README.md).
All default examples run locally. Hosted tracing and experiments are implemented
as explicitly opt-in paths and remain unexecuted pending cloud approval.

| Roadmap topics | Executable lesson or guide |
| --- | --- |
| LangSmith, traces, runs and hierarchy | [SDK local run trees](05-langsmith/day-13/01_trace_hierarchy.py) |
| Agent inspection, tool monitoring and failure debugging | [Local callback collector](05-langsmith/day-13/02_agent_inspection.py) |
| Token usage, latency and cost tracking | [Usage and cost arithmetic](05-langsmith/day-13/03_usage_latency_cost.py), optional real local Ollama mode |
| Sensitive data and tracing privacy | [Trace field allowlists](05-langsmith/day-13/04_trace_privacy.py) |
| Hosted trace inspection | [Opt-in hosted trace](05-langsmith/day-13/05_hosted_trace_opt_in.py), default plan only |
| Evaluation datasets and expected outputs | [Versioned examples](05-langsmith/day-14/01_dataset_and_expected_outputs.py) |
| Deterministic evaluators | [SDK RunEvaluator](05-langsmith/day-14/02_deterministic_evaluation.py) |
| Retrieval, groundedness, citation and tool selection accuracy | [Separate evidence scores](05-langsmith/day-14/03_retrieval_grounding_tools.py) |
| LLM-as-a-judge | [Rubric and optional local Ollama judge](05-langsmith/day-14/04_local_llm_judge.py) |
| Regression testing | [Release gate with failing candidate](05-langsmith/day-14/05_regression_gate.py) |
| Production monitoring | [Metric/alert arithmetic](05-langsmith/day-14/06_production_monitoring.py) |
| Hosted evaluation experiments | [Opt-in experiment](05-langsmith/day-14/07_hosted_experiment_opt_in.py), default plan only |
| Deployment architecture | [Production design and exercise](05-langsmith/day-14/README.md#production-architecture) |

### Day 13 — Observability and debugging

Topics:

- LangSmith.
- Traces.
- Runs.
- Trace hierarchy.
- Agent execution inspection.
- Tool execution monitoring.
- Token usage.
- Latency.
- Cost tracking.
- Debugging failures.
- Sensitive data and tracing privacy.

Expected outcome: observe and debug a complete AI workflow.

### Day 14 — Evaluation and production architecture

Topics:

- Evaluation datasets.
- Expected outputs.
- Deterministic evaluators.
- LLM-as-a-judge.
- Retrieval evaluation.
- Groundedness.
- Citation accuracy.
- Tool selection accuracy.
- Regression testing.
- Production monitoring.
- Deployment architecture.

Expected outcome: understand how to evaluate and operate a production-ready agent.

# Day 15 — Production-oriented application architecture

At the learner's explicit request, consolidate Days 1–14 before studying CHANIN.
[Day 15](05-langsmith/day-15/README.md) reuses the Alpha/Beta support domain.

- Modular services, tools and thin graph nodes with structured state/outputs.
- Four primary nodes: retrieve, generate, validate and finalize; conditional abstention.
- Local-first execution, optional local Ollama generation and structured judging.
- SQLite checkpoints, unique threads and durable generation tasks across restarts.
- Separate application execution, offline evaluation, release gate and asynchronous
  post-response evaluation; monitoring, coverage and configurable alerts.
- Optional hosted traces/experiments, local no-network tests and a guided study order.

Expected outcome: trace how a maintainable application connects the isolated
concepts. Preparation does not imply Day 15 learner mastery.

# Final capstone project — CHANIN

Use my existing LegalTech project, CHANIN, as the final practical application.

CHANIN is a legal AI solution focused on Peruvian constitutional law, particularly amparo and habeas corpus.

The proposed architecture should include:

- User question.
- Intent classification.
- Conditional routing.
- Legal legislation retrieval through SPIJ MCP.
- Jurisprudence retrieval through RAG.
- Hybrid retrieval.
- Source validation.
- Response generation.
- Citation verification.
- Conditional regeneration.
- Human approval when appropriate.
- Persistent workflow state.
- Observability.
- Automated evaluation.

Use synthetic or public legal examples during development. Never invent legal citations or use confidential client information.

The learner explicitly authorized early preparation of the [capstone](06-capstone-chanin/README.md).
Prerequisite study and capstone completion still require learner confirmation.


Treat days as learning units, not deadlines. Advance only after confirmation.
