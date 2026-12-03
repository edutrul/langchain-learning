"""Purpose: try two backups in order after primary retries are exhausted.

Case 1: primary fails three times, backup one fails, backup two succeeds.
Case 2: primary fails three times, backup one succeeds, backup two is skipped.
Local deterministic simulations only: no LLM, network, waiting or paid API.
The earlier 04_retry_then_fallback.py remains a separate example.
"""

from langchain_core.runnables import RunnableLambda

# Simple sequential teaching state, reset for each case.
# Do not share global counters/settings across concurrent production requests.
primary_attempts = 0
first_backup_available = False


def primary_operation(text: str) -> str:
    """Always raise a simulated TimeoutError, with visible attempt numbering."""
    global primary_attempts
    primary_attempts += 1
    print(f"Primary attempt {primary_attempts}: simulated failure")
    raise TimeoutError("Primary unavailable")


def first_backup_operation(text: str) -> str:
    """Either fail or return a string, depending on the case's simulation flag."""
    print("Backup 1 received:", repr(text))
    if not first_backup_available:
        print("Backup 1: simulated failure")
        raise TimeoutError("Backup 1 unavailable")
    return f"Backup 1: {text.upper()}"


def second_backup_operation(text: str) -> str:
    """Return a backup string using the original input."""
    print("Backup 2 received:", repr(text))
    return f"Backup 2: {text.upper()}"


primary = RunnableLambda(primary_operation)
backup_one = RunnableLambda(first_backup_operation)
backup_two = RunnableLambda(second_backup_operation)

retrying_primary = primary.with_retry(
    retry_if_exception_type=(TimeoutError,),
    stop_after_attempt=3,  # Three TOTAL primary calls, not three extra retries.
    wait_exponential_jitter=False,  # No waiting for this local simulation.
)

# The list's order matters. Try backup_one before backup_two.
# Neither backup has its own retry wrapper: each runs at most once per invoke.
resilient_step = retrying_primary.with_fallbacks(
    [backup_one, backup_two],
    exceptions_to_handle=(TimeoutError,),  # Comma creates a one-item tuple.
)

print("=== Case 1: backup 1 fails, backup 2 succeeds ===")
primary_attempts = 0
first_backup_available = False
print("Result:", resilient_step.invoke("hello"))

print("----")
print("=== Case 2: backup 1 succeeds, backup 2 is skipped ===")
primary_attempts = 0
first_backup_available = True
print("Result:", resilient_step.invoke("hello"))

# All components accept str and return str on success (primary always raises
# in this simulation). Backups receive the original input, not prior errors.
# A handled TimeoutError advances the list. An unhandled ValueError escapes.
# If every operation fails, invoke can still raise; fallbacks cannot guarantee success.
# Your task: swap the fallback list order. Predict both outputs, then run.
# Next, restore the order and compare False versus True for backup 1.

# Verified terminal output:
# === Case 1: backup 1 fails, backup 2 succeeds ===
# Primary attempt 1: simulated failure
# Primary attempt 2: simulated failure
# Primary attempt 3: simulated failure
# Backup 1 received: 'hello'
# Backup 1: simulated failure
# Backup 2 received: 'hello'
# Result: Backup 2: HELLO
# ----
# === Case 2: backup 1 succeeds, backup 2 is skipped ===
# Primary attempt 1: simulated failure
# Primary attempt 2: simulated failure
# Primary attempt 3: simulated failure
# Backup 1 received: 'hello'
# Result: Backup 1: HELLO
