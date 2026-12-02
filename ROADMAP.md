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

Do not implement this capstone until we complete the prerequisite lessons.


Treat days as learning units, not deadlines. Advance only after confirmation.
