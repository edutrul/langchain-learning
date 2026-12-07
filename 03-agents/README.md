# Agents and tool calling — Days 7–9

These days are prepared at your explicit request. Preparation does not mark
them completed or advance your current learning position. Follow one example
at a time and confirm understanding before continuing.

| Day | Guide | Problem |
| --- | --- | --- |
| 7 | [Tool calling fundamentals](day-07/README.md) | Who requests a tool, and who executes it? |
| 8 | [LangChain agents](day-08/README.md) | Who manages the repeated model/tool exchange? |
| 9 | [Reliable agents and MCP](day-09/README.md) | Who controls permissions, failures, limits, and approval? |

## Environment

Open any exercise directly in your IDE with the existing `.venv` interpreter.
All scripts locate their resources without relying on the terminal's working
directory. Run scripts independently; they do not import other lesson scripts.
The MCP client starts its companion server as a separate process.

Real inference uses the already installed **`qwen3:8b`** through local Ollama.
The local model list reports tool support for Qwen3 and Llama 3.1; the Gemma 3
models used in previous lessons do not report tool support. No model download,
paid API, or cloud tracing is needed. Start Ollama before model exercises.
`OLLAMA_AGENT_MODEL` optionally selects another installed tool-capable Ollama
model. The examples disable Qwen3 thinking with `reasoning=False` to keep the
tool exchange small. Other model families may interpret that option differently.

The only added direct dependency is `mcp==2.3.0` for Day 9. It is pinned in
the root requirements and the installed environment is recorded in the lock
file. No LangChain or Ollama package upgrade is required.

```bash
rtk proxy .venv/bin/python 03-agents/day-07/01_tool_definition.py
rtk proxy .venv/bin/python 03-agents/day-07/04_manual_agent_loop.py
rtk proxy .venv/bin/python 03-agents/day-09/06_mcp_client.py --agent
```

## What changes from LCEL?

```text
Fixed pipeline:  input -> predetermined steps -> output

Agent:          messages -> model -> tool requests?
                              ^          |
                              |          v
                              +-- tool results
                              |
                         final answer when no more calls are requested
```

Python still executes tools. The LLM generates their names and arguments.
Application policy determines which requested actions are allowed.

Day 7 exposes this loop directly before Day 8 delegates it to `create_agent`.
Day 9 uses scripted models where reproducible failures matter; the README and
script clearly label those fixtures. Scripted decisions do not demonstrate LLM
reasoning quality. Real Ollama tool selection is covered separately.

Day 9's approval example briefly uses a checkpointer and resume command as
required plumbing. Full LangGraph orchestration and persistence remain in
Days 10–12. No capstone or private CHANIN integration is implemented here.
