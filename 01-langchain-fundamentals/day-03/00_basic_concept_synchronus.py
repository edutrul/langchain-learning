"""Purpose: compare blocking, sequential async, concurrent async and timeout.

This expands your own practice file. The timed cases use asyncio.sleep,
not real network calls. Running all examples takes roughly 13 seconds.
"""

import time
import asyncio

def hello():
    """Original blocking example. Optional: call hello() outside async code.

    time.sleep blocks the calling thread for 5 seconds. This function is kept
    for comparison but is not called by main below.
    """
    time.sleep(5)
    print("Hello")


async def helloAsync(name, seconds):
    """Print a name before/after a cooperative async wait. Returns None.

    name is str, seconds is a number of seconds. Calling helloAsync(...) makes
    a coroutine object; it needs to be awaited or scheduled to execute.
    """
    print(f"Starting {name}")
    try:
        await asyncio.sleep(seconds)
    except asyncio.CancelledError:
        print(f"Cancelled {name}")
        raise  # Preserve cancellation so wait_for can report TimeoutError.
    print(f"Finished {name}")


async def main_sequential():
    """Wait for A, then start B: approximately 5 + 2 = 7 seconds."""
    print("=== Sequential awaits: A completes before B starts ===")
    await helloAsync("A", 5)
    await helloAsync("B", 2)
    # No comma needed after await. A trailing comma creates an unused tuple
    # containing the awaited result (None here). It does NOT start concurrency.


async def main_concurrent():
    """Schedule A and B together: approximately max(5, 2) = 5 seconds."""
    print("=== Concurrent waits: B finishes before A ===")
    await asyncio.gather(
        helloAsync("A", 5),
        helloAsync("B", 2),
    )
    # gather schedules these coroutines concurrently, then awaits both.
    # They overlap while sleeping. They are not two CPU threads.
    # These commas separate gather's arguments, unlike the unused tuple above.


async def main_timeout():
    """Allow 1 second for C, which requests a 5-second wait."""
    print("=== Timeout: C is cancelled before finishing ===")
    # Your observed experiment, keeping C's requested wait at 5 seconds:
    # timeout=1, 2, 3 or 4 -> timed out before C finished.
    # timeout=5 -> also timed out in your run (deadline boundary).
    # timeout=6 -> C completed normally and printed "Finished C".
    # A 5-second sleep resumes only when scheduled after its wait. Setting
    # the deadline to exactly 5 leaves no margin for starting/resuming C.
    # Do not rely on an exact-boundary result across machines or executions.
    # If you change the timeout below, update the label/error text too.
    try:
        await asyncio.wait_for(helloAsync("C", 5), timeout=1)
    except TimeoutError:
        print("Caller handled TimeoutError: C exceeded 1 second")
    # No "Finished C" is expected: cancellation interrupts its async sleep.
    # wait_for waits for cancellation to finish, so cleanup can add time.


async def main():
    """Run the three demonstrations in order inside one event loop."""
    await main_sequential()
    print("----")
    await main_concurrent()
    print("----")
    await main_timeout()
    print("=== Finished normally ===")


# asyncio.run creates the event loop and drives main to completion.
# This guard keeps the examples from running automatically when imported.
if __name__ == "__main__":
    asyncio.run(main())

# Expected output for these original delays (verified by running this file):
# === Sequential awaits: A completes before B starts ===
# Starting A
# Finished A
# Starting B
# Finished B
# ----
# === Concurrent waits: B finishes before A ===
# Starting A
# Starting B
# Finished B
# Finished A
# ----
# === Timeout: C is cancelled before finishing ===
# Starting C
# Cancelled C
# Caller handled TimeoutError: C exceeded 1 second
# === Finished normally ===

# Your task: change only C's timeout to 6. Predict whether C finishes.
# Next, compare sequential and concurrent ordering with A=2 and B=5.
# Scheduling affects exact elapsed time: these durations are approximations.
# Do not put blocking time.sleep() in these async functions; it prevents the
# event loop from promptly processing other coroutines and timeout timers.
