"""Purpose: enforce an actual waiting limit on a cooperative async operation.

Compare native Python with a LangChain Runnable, then observe cancellation.
Uses local asyncio.sleep to simulate waiting. No LLM or network call is made.
Unlike earlier exercises, we do not manually raise TimeoutError.
"""

import asyncio

from langchain_core.runnables import RunnableLambda


async def simulated_request(delay_seconds: float) -> str:
    """Wait asynchronously and return str, unless the operation is cancelled.

    async def defines a coroutine function. Calling it creates a coroutine
    object; await or an asyncio runner is needed to execute its body.
    """
    print(f"Operation started: requested delay {delay_seconds} seconds")
    try:
        # await suspends this coroutine while waiting, allowing the event loop
        # to run other tasks, including the deadline timer. No time.sleep().
        await asyncio.sleep(delay_seconds)
    except asyncio.CancelledError:
        # Cancellation arrives here during the cooperative sleep.
        print("Operation cancelled before completion")
        raise  # Re-raise so cancellation reaches wait_for correctly.
    print("Operation completed")
    return "DONE"


# ainvoke means asynchronous invocation: LangChain's async execution method.
# step.ainvoke(input) creates a coroutine; await it to execute and get its result.
# It does not automatically give you an AIMessage: our function returns str.
# RunnableLambda recognizes this async function. Use ainvoke(), not invoke().
# The sync-only invoke path cannot run this async-only function.
step = RunnableLambda(simulated_request)


async def main() -> None:
    """Run three independent examples sequentially inside one event loop."""
    print("=== Case 1: native Python, finishes before deadline ===")
    # wait_for(awaitable, timeout=seconds) adds a deadline to an operation.
    # If it finishes in time, return its result immediately (no extra waiting).
    # Otherwise request cancellation, wait for it, then raise TimeoutError.
    # await pauses THIS coroutine. Other scheduled tasks and timers can run.
    # Async does not mean the next line runs before this result is available.
    result = await asyncio.wait_for(
        simulated_request(0.05),  # Expected work duration in seconds.
        timeout=1.0,              # Waiting limit in seconds.
    )
    print("Result:", result)

    print("----")
    print("=== Case 2: LangChain ainvoke, finishes before deadline ===")
    # Without a deadline, we could write: result = await step.ainvoke(0.05).
    # Here ainvoke supplies the async operation and wait_for adds its deadline.
    # Awaited result: "DONE" (str). ainvoke alone does not enforce a time limit.
    result = await asyncio.wait_for(step.ainvoke(0.05), timeout=1.0)
    print("Result:", result)

    print("----")
    print("=== Case 3: deadline expires, operation is cancelled ===")
    try:
        # The operation wants 1 second, but we allow only 0.05 seconds.
        result = await asyncio.wait_for(step.ainvoke(1.0), timeout=0.05)
        print("Result:", result)  # Not reached for these original settings.
    except TimeoutError:
        # wait_for cancels the task and raises TimeoutError to the caller.
        print("Caller handled TimeoutError: waiting limit exceeded")

    print("=== Finished normally ===")


# asyncio.run creates the event loop and runs main to completion.
# This guard executes main only when this file is run directly, not imported.
if __name__ == "__main__":
    asyncio.run(main())

# Cancellation is cooperative, not a universal way to kill arbitrary work.
# Blocking code, background threads and remote servers may continue working.
# wait_for waits for cancellation to finish, so cleanup can exceed the limit.
# Your exercise: change Case 3's timeout from 0.05 to 2.0. Predict the events.
# Then restore it and shorten the work delay from 1.0 to 0.01. What changes?

# Verified terminal output:
# === Case 1: native Python, finishes before deadline ===
# Operation started: requested delay 0.05 seconds
# Operation completed
# Result: DONE
# ----
# === Case 2: LangChain ainvoke, finishes before deadline ===
# Operation started: requested delay 0.05 seconds
# Operation completed
# Result: DONE
# ----
# === Case 3: deadline expires, operation is cancelled ===
# Operation started: requested delay 1.0 seconds
# Operation cancelled before completion
# Caller handled TimeoutError: waiting limit exceeded
# === Finished normally ===
