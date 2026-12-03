"""Purpose: retry the primary operation before switching to a backup.

Case 1: primary fails twice, then succeeds. No backup is needed.
Case 2: primary fails all three allowed attempts. The backup then runs once.
These are local simulations: no model, network request, waiting or paid API.
"""

from langchain_core.runnables import RunnableLambda

# Teaching-only state for this sequential simulation. Reset before each case.
# Shared global counters are not suitable for concurrent production requests.
attempts = 0
failures_before_success = 2


def primary_operation(text: str) -> str:
    """Return str after the configured number of simulated TimeoutErrors."""
    global attempts
    attempts += 1
    print(f"Primary attempt {attempts}")
    if attempts <= failures_before_success:
        print('\'---- Simulated primary failure...')
        raise TimeoutError("Simulated primary unavailable")
    return f"Primary: {text.upper()}"


def backup_operation(text: str) -> str:
    """Receive the original input and return a backup string."""
    print("Backup received:", repr(text))
    return f"Backup: {text.upper()}"


primary = RunnableLambda(primary_operation)
backup = RunnableLambda(backup_operation)

# Step 1: wrap only the PRIMARY with a retry policy.
retrying_primary = primary.with_retry(
    retry_if_exception_type=(TimeoutError,),  # Comma creates a one-item tuple.
    stop_after_attempt=3,  # Initial attempt plus at most two retries.
    wait_exponential_jitter=False,  # Skip waiting in this local exercise.
)

# Step 2: wrap that retrying operation with a fallback policy.
# The backup runs only if the inner wrapper ultimately raises TimeoutError.
# Backup has NO retry wrapper here. All components take str and return str.
resilient_step = retrying_primary.with_fallbacks(
    [backup],
    exceptions_to_handle=(TimeoutError,),
)

print("=== Case 1: primary recovers on attempt 3 ===")
attempts = 0
failures_before_success = 2
print("Result:", resilient_step.invoke("hello"))

print("----")
print("=== Case 2: primary exhausts attempts, backup takes over ===")
attempts = 0
failures_before_success = 3
print("Result:", resilient_step.invoke("hello"))

# Both policy methods return new wrappers, rather than running the operations.
# Execution starts at invoke(). Success returns immediately: no extra attempts.
# If backup also fails, the call can still raise. Fallback is not a guarantee.
# Your task: change stop_after_attempt from 3 to 2. Predict both results.
# Then restore 3 and set Case 1's failures_before_success to 0. What runs?

# Verified terminal output:
# === Case 1: primary recovers on attempt 3 ===
# Primary attempt 1
# Primary attempt 2
# Primary attempt 3
# Result: Primary: HELLO
# ----
# === Case 2: primary exhausts attempts, backup takes over ===
# Primary attempt 1
# Primary attempt 2
# Primary attempt 3
# Backup received: 'hello'
# Result: Backup: HELLO
