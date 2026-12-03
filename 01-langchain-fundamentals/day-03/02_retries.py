"""Purpose: retry temporary failures with a bounded number of attempts.

A deterministic local simulation fails on its first two attempts and succeeds
on its third. Compare no retry, successful recovery and an exhausted limit.
There is no network request, LLM, random failure or real timeout in this file.
"""

from langchain_core.runnables import RunnableLambda

# A global counter makes the simulation easy to see. It is only a teaching
# simplification for a sequential script, not safe state for concurrent requests.
attempts = 0


def simulate_request(text: str) -> str:
    """Raise TimeoutError twice, then return the uppercase input on attempt 3.

    Input: str. Output: str on success, otherwise raises TimeoutError.
    Reset attempts before each independent demonstration below.
    """
    global attempts  # Reassign the module-level counter, not a local variable.
    attempts += 1   # Equivalent to attempts = attempts + 1.
    print(f"Attempt {attempts}")
    if attempts < 3:
        raise TimeoutError("Simulated temporary failure")
    return text.upper()


step = RunnableLambda(simulate_request)

print("=== Case 1: no retry ===")
attempts = 0
try:
    print("Result:", step.invoke("hello"))
except TimeoutError as error:
    print("Stopped:", error)

print("----")
print("=== Case 2: up to 3 attempts, succeeds on the third ===")
attempts = 0
# with_retry() returns a NEW Runnable wrapper. step itself stays unchanged.
reliable_step = step.with_retry(
    retry_if_exception_type=(TimeoutError,),  # One-item tuple: the comma matters.
    stop_after_attempt=3,  # 3 TOTAL attempts: initial call plus at most 2 retries.
    wait_exponential_jitter=False,  # No waiting in this local teaching example.
)
print("Result:", reliable_step.invoke("hello"))

print("----")
print("=== Case 3: only 2 attempts, limit exhausted ===")
attempts = 0
limited_step = step.with_retry(
    retry_if_exception_type=(TimeoutError,),
    stop_after_attempt=2,
    wait_exponential_jitter=False,
)
try:
    print("Result:", limited_step.invoke("hello"))
except TimeoutError as error:
    # The wrapper re-raises the final exception after exhausting the limit.
    print("Gave up:", error)

print("=== Finished normally ===")

# Your task: change Case 3's limit from 2 to 3. Predict its output, then run.
# Later try limit=5: does success on attempt 3 stop further attempts?
# Never retry everything blindly: invalid input needs correction, not repetition.

# Verified terminal output:
# === Case 1: no retry ===
# Attempt 1
# Stopped: Simulated temporary failure
# ----
# === Case 2: up to 3 attempts, succeeds on the third ===
# Attempt 1
# Attempt 2
# Attempt 3
# Result: HELLO
# ----
# === Case 3: only 2 attempts, limit exhausted ===
# Attempt 1
# Attempt 2
# Gave up: Simulated temporary failure
# === Finished normally ===
