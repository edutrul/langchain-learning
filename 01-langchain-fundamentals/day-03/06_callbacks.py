"""Purpose: observe execution without logging inside the processing function.

A callback handler prints start, success and error events emitted by LangChain.
The processing function only transforms input or raises an input error.
All examples run locally, without an LLM, network call or cloud tracing.
"""

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableLambda


class ConsoleEvents(BaseCallbackHandler):
    """Handle selected LangChain events by printing them to the terminal.

    These method names are framework hooks, not arbitrary names. LangChain
    calls them at the corresponding lifecycle events. They return None.
    """

    def on_chain_start(self, serialized, inputs, **kwargs):
        """Observe a start. Here inputs is the original string, not a dict.

        serialized is framework serialization information (unused here).
        **kwargs collects extra named arguments into a dictionary, including
        name, tags, metadata and execution identifiers supplied by LangChain.
        """
        print("[START] Name:", kwargs.get("name"))
        print("[START] Input:", repr(inputs))
        print("[START] Tags:", kwargs.get("tags", []))
        print("[START] Metadata:", kwargs.get("metadata", {}))

    def on_chain_end(self, outputs, **kwargs):
        """Observe success. Here outputs is the returned string."""
        print("[END] Output:", repr(outputs))

    def on_chain_error(self, error, **kwargs):
        """Observe a raised exception. This does not catch it for the caller."""
        print(f"[ERROR] {type(error).__name__}: {error}")


def clean_title(text: str) -> str:
    """Return a clean title, or reject empty input. Contains no logging."""
    if not text.strip():
        raise ValueError("Title must not be empty")
    return text.strip().upper()


step = RunnableLambda(clean_title)
handler = ConsoleEvents()  # Handler instance, not the class itself.
run_config = {
    "callbacks": [handler],  # A list of event handlers to notify.
    "run_name": "clean_title_demo",
    "tags": ["day-03", "callbacks"],
    "metadata": {"exercise": "callbacks"},
}

print("=== Case 1: no console callback ===")
print("Result:", step.invoke("  hello  "))

print("----")
print("=== Case 2: observe a successful run ===")
result = step.invoke("  hello  ", config=run_config)
print("Caller received:", result)

print("----")
print("=== Case 3: observe a failed run ===")
try:
    step.invoke("", config=run_config)
except ValueError as error:
    # Callback reports the error; this except block handles it for the caller.
    print("Caller handled:", error)

print("=== Finished normally ===")

# Success: START -> clean_title -> END -> caller gets str.
# Failure: START -> clean_title raises -> ERROR -> caller handles exception.
# No retry or fallback is enabled just by attaching a callback handler.
# Your task: change run_name/tags, then see which event messages change.
# Next, supply valid text in Case 3 and predict whether ERROR appears.

# Verified terminal output:
# === Case 1: no console callback ===
# Result: HELLO
# ----
# === Case 2: observe a successful run ===
# [START] Name: clean_title_demo
# [START] Input: '  hello  '
# [START] Tags: ['day-03', 'callbacks']
# [START] Metadata: {'exercise': 'callbacks'}
# [END] Output: 'HELLO'
# Caller received: HELLO
# ----
# === Case 3: observe a failed run ===
# [START] Name: clean_title_demo
# [START] Input: ''
# [START] Tags: ['day-03', 'callbacks']
# [START] Metadata: {'exercise': 'callbacks'}
# [ERROR] ValueError: Title must not be empty
# Caller handled: Title must not be empty
# === Finished normally ===
