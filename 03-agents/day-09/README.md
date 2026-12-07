# Day 9 — Reliable agents and MCP

Problem: an agent can request invalid operations, repeat calls, or act on
untrusted content. The application must enforce execution policy and preserve
an inspectable tool-result trail. Then it can extend that boundary to an MCP
service. These examples use synthetic support data only.

Prepared at your request, not learner-completed. Work through one section at
a time. The first four scripts use explicit fixtures or scripted models so
that failures are reproducible; they do not measure LLM decision quality.

## 1. Make an expected tool failure visible

[01_tool_errors.py](01_tool_errors.py) deliberately requests division by zero.
`@wrap_tool_call` receives the tool-call request and a handler that normally
executes it. The wrapper catches the expected `ValueError` and returns an error
`ToolMessage` with the original request ID.

```text
scripted AIMessage requests divide(10, 0)
                  |
           wrap_tool_call
                  |
         handler -> divide raises ValueError
                  |
        matching ToolMessage(status="error")
                  |
          next model turn -> final message
```

In plain Python you would put `try/except` around your dispatcher. Middleware
lets the framework loop reuse that policy. This wrapper does not retry an
invalid mathematical operation or claim the division succeeded. Unexpected
exceptions propagate; avoid hiding programming errors behind fake results.

| Component | Input | Output |
| --- | --- | --- |
| `divide` | Integer numerator and denominator | `float`, or `ValueError` |
| `handle_tool_error` | Tool-call request and execution handler | Normal result or error `ToolMessage` |
| `ScriptedModel` | Message history | Predefined `AIMessage` |

The fixture subclasses a fake model and implements `bind_tools` by returning
itself. That method ignores schemas; it exists only to exercise the real agent
runtime with prescribed messages. The final text is scripted too.

Exercise: add an independent argument constraint for a permitted range. Decide
which error should reach the model and which should stop execution.
Assessment: why must an error reply retain the original tool-call ID?

## 2. Stop repeated execution

[02_execution_limits.py](02_execution_limits.py) uses a fake model whose only
response requests `ping`. Without a budget it keeps requesting it.

The script runs two separate agents: one with a two-model-call budget, another
with a two-tool-call budget. Both use `exit_behavior="error"` and verify the
expected exception class. A graph recursion ceiling provides another bound.

```text
model -> ping -> model -> ping -> attempt another call -> budget exception
```

| Control | Measures | Does not measure |
| --- | --- | --- |
| `ModelCallLimitMiddleware(run_limit=2)` | Model calls within the run | Elapsed seconds |
| `ToolCallLimitMiddleware(run_limit=2)` | Tool calls within the run | Number of model tokens |
| `recursion_limit` | Graph execution steps | Individual request timeout |

Both middleware constructors return middleware objects; `create_agent` installs
them. The invocation either returns state or raises the relevant limit error.
A normal Python loop could count calls and raise after the same budget.

An application also needs request timeouts and, where appropriate, an overall
deadline or cancellation policy. These scripts show call budgets, not a full
resource-isolation system. Retrying writes requires idempotency, rather than
blindly applying model retries to every action.

Exercise: change each run limit to 1 and inspect where execution stops.
Assessment: can a tool-call budget alone stop a slow model request? Why might a
model turn contain more than one tool call?

## 3. Permissions and untrusted tool content

[03_permissions_and_injection.py](03_permissions_and_injection.py) uses a
synthetic note containing an instruction to call a nonexistent deletion tool.
It then explicitly tests such a request and a cross-product read.

```text
requested call + trusted allowed_products
                     |
              application dispatcher
                /                \
         allowed read       forbidden name/scope
              |                     |
        tool executes       error ToolMessage
```

| Component | Input | Output |
| --- | --- | --- |
| `execute_allowed` | Tool-call dictionary, trusted product set | `ToolMessage` |
| `read_note` | Allowed product string | Synthetic note `str` |

The dispatcher checks the tool name and resource scope before execution. The
hostile text is data, not permission. No deletion implementation exists. The
model cannot expand the allowlist by generating a different name or claiming
an admin role in its arguments. In the minimal example, the dispatcher is plain
Python; a real agent can enforce the same policy in its tool wrapper.

Prompt instructions to ignore embedded commands help guide behavior, but they
are not an authorization boundary. This test proves that these two forbidden
operations are blocked. It does not prove universal prompt-injection prevention,
protect every possible data flow, or ensure the final answer is grounded.

Exercise: add a third product to the trusted allowed set and test access before
and after that change. Assessment: who should populate this set in a real app?

## 4. Pause before an action for human review

[04_human_approval.py](04_human_approval.py) registers a simulated ticket-writing
tool. Its only effect is appending to an in-memory list. The scripted model
requests the action, and `HumanInTheLoopMiddleware` interrupts before it runs.

```text
tool request -> approval interrupt -> inspect action and arguments
                                         |
                            explicit approve or reject decision
                                /                   \
                          execute                 skip
                                \                   /
                                  resume agent
```

The `InMemorySaver` and `thread_id` retain paused execution so
`Command(resume={"decisions": [...]})` can continue it. This is required
plumbing here; persistence internals remain a Day 12 topic. The in-memory
checkpointer does not survive a process restart.

| Component | Input | Output |
| --- | --- | --- |
| Initial agent `.invoke` | Message state and thread config | State containing `__interrupt__` |
| Interrupt value | Attribute lookup | Action requests and allowed review decisions |
| Resume invocation | `Command` containing review decisions, same thread | Completed state |
| `create_ticket` | Title string | Confirmation `str`, plus in-memory append |

Default mode explicitly supplies rejection. `--decision approve` supplies
approval. The example is an automated demonstration of the review interface;
it does not wait for interactive input. A real UI must obtain the decision
from the authorized reviewer. The script asserts no action occurred before
the decision and exactly the expected count afterward.

```bash
rtk proxy .venv/bin/python 03-agents/day-09/04_human_approval.py
rtk proxy .venv/bin/python 03-agents/day-09/04_human_approval.py --decision approve
```

Native Python would store a pending request and branch on the review result;
middleware preserves the agent's paused workflow for you.
Exercise: change the simulated title and inspect the interrupt before approval.
Assessment: why must resume use the same thread? Does receiving a request mean
the action already ran?

## 5–6. Adapt an external MCP service into an agent tool

Problem: a tool lives in a different process. Your agent needs a client to
discover its contract, call it and translate its result into model-visible
content.

[05_local_mcp_server.py](05_local_mcp_server.py) exposes one synthetic read-only
tool using the stable official MCP SDK's `MCPServer`.
[06_mcp_client.py](06_mcp_client.py) launches that server and owns the connection.
You normally run only the client; it manages the server subprocess lifecycle.

```text
direct Python call OR create_agent's tool request
                         |
              local LangChain @tool wrapper
                         |
                   MCP Client
                         |
                 stdio subprocess
                         |
            synthetic-support MCPServer
                         |
                  lookup_product
```

| Component | Input | Output |
| --- | --- | --- |
| `StdioServerParameters` | Fixed executable and script path | Subprocess configuration |
| `Client` async context | Server configuration | Connected client during the block |
| `client.list_tools()` | No required arguments | `ListToolsResult` containing tool definitions |
| `client.call_tool` | Approved name and arguments dictionary | `CallToolResult` |
| Local async `lookup_product` wrapper | Product string | Joined text content `str` |
| `agent.ainvoke` in `--agent` mode | Message state | Final agent state |

The client checks that the expected tool exists, prints its remote schema,
and explicitly wraps only that approved tool. The wrapper declares the matching
local argument type, checks the permitted product values, checks `is_error`,
and extracts `TextContent` blocks. It is a deliberately small hand-written
adapter rather than a generic tool-discovery framework. Native orchestration
calls it with `.ainvoke`; agent mode lets the LLM choose its arguments.

The fixed server command comes from application code. Never execute arbitrary
MCP launch commands supplied by an LLM or untrusted note. The async connection
must remain open until the agent's remote tool calls finish. For a production
remote service, authentication, per-user scope, deadlines and error policy
must be enforced at the service boundary too. No real account or remote API is
connected by these exercises.

The current LangChain `MCPAdapter` namespace is marked beta, so this lesson uses
stable `mcp==2.3.0` SDK APIs plus an explicit LangChain wrapper. This also makes
the translation visible. We do not install the older replacement-bound adapter
package or enable cloud services.

```bash
rtk proxy .venv/bin/python 03-agents/day-09/06_mcp_client.py
rtk proxy .venv/bin/python 03-agents/day-09/06_mcp_client.py --agent
```

Exercise: add a second read-only tool to the server yourself. Discover it,
inspect its schema, and explicitly add its client wrapper before registering
it with the agent. Assessment: which process executes the remote function?
Why does discovering a tool not automatically grant permission to execute it?

## Observed verification

| Example | Observed behavior |
| --- | --- |
| Tool error | Division by zero produced an error ToolMessage; agent completed |
| Budgets | Expected model-call and tool-call limit exceptions stopped the loop |
| Permissions | Hostile note returned as data; deletion and Beta read were denied |
| Reject | Write list remained empty before and after review |
| Approve | Write list was empty before review and contained one title afterward |
| MCP direct | Discovered `lookup_product`; returned Alpha export documentation |
| MCP agent | Local Qwen3 answered using the synthetic Alpha export service |

Failure and review examples use scripted messages; MCP agent mode uses real
local inference. Generated answers can vary. These checks do not mark learner
mastery, production security, or real external-service integration complete.

Regression checks run without Ollama or paid services:

```bash
rtk proxy .venv/bin/python -m unittest discover -s tests -v
```

## Official references

- [Built-in middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [Human review](https://docs.langchain.com/oss/python/langchain/human-in-the-loop)
- [LangChain MCP integration and beta status](https://docs.langchain.com/oss/python/langchain/mcp)
- [MCP SDK v2.3.0](https://github.com/modelcontextprotocol/python-sdk/tree/v2.3.0)
- [MCP client lifecycle and results](https://py.sdk.modelcontextprotocol.io/client/)
