"""Purpose: switch to a backup operation when the primary operation fails.

Compare primary success, recovery through a backup, and an error that should
not trigger fallback. All operations are local, deterministic simulations.
No LLM, API key, network request or real timeout is involved.
"""

from langchain_core.runnables import RunnableLambda


def primary_operation(text: str) -> str:
    """Uppercase text, or raise a simulated failure. Input/output: str.

    The literal input "offline" triggers our simulated TimeoutError.
    Empty/whitespace-only text raises ValueError: invalid input, not an outage.
    """
    print("Primary received:", repr(text))
    if not text.strip():
        raise ValueError("Text must not be empty")
    if text == "offline":
        raise TimeoutError("Simulated primary service unavailable")
    return f"Primary: {text.upper()}"


def backup_operation(text: str) -> str:
    """Return a backup result using the same input string."""
    print("Backup received:", repr(text))
    return f"Backup: {text.upper()}"


primary = RunnableLambda(primary_operation)
backup = RunnableLambda(backup_operation)

# with_fallbacks returns a NEW wrapper; it does not change primary or run it.
# [backup] is an ordered list of alternatives, used only after a handled error.
resilient_step = primary.with_fallbacks(
    [backup],
    exceptions_to_handle=(TimeoutError,),  # One-item tuple of exception classes.
)

print("=== Case 1: primary succeeds, backup is not called ===")
print("Result:", resilient_step.invoke("hello"))

print("----")
print("=== Case 2: primary times out, backup succeeds ===")
# The same string "offline" reaches both primary and backup.
# This is a simulation switch, not a real check of network availability.
print("Result:", resilient_step.invoke("offline"))

print("----")
print("=== Case 3: invalid input, no fallback for ValueError ===")
try:
    print("Result:", resilient_step.invoke(""))
except ValueError as error:
    # Only TimeoutError triggers this fallback policy. We handle other errors
    # at the caller, instead of silently disguising invalid input as success.
    print("Rejected:", error)

print("=== Finished normally ===")

# Retry: repeat the SAME operation. Fallback: try a DIFFERENT operation.
# Both wrappers keep the input/output contract: str -> str in this example.
# Your task: change Case 2 to "hello". Predict whether backup runs, then try.
# Next, make backup raise TimeoutError. Catch it at the call site and observe
# that a backup is not a guarantee of success. See README.md.

# Verified terminal output:
# === Case 1: primary succeeds, backup is not called ===
# Primary received: 'hello'
# Result: Primary: HELLO
# ----
# === Case 2: primary times out, backup succeeds ===
# Primary received: 'offline'
# Backup received: 'offline'
# Result: Backup: OFFLINE
# ----
# === Case 3: invalid input, no fallback for ValueError ===
# Primary received: ''
# Rejected: Text must not be empty
# === Finished normally ===
