"""
Understand Future objects and asynchronous task execution.

KEY CONCEPTS:
- Future: An object representing the eventual result of an operation.
- ThreadPoolExecutor: Manages a pool of worker threads.
- Concurrency: Multiple tasks can make progress independently.
- Blocking: Waiting for an operation to complete before continuing.
- Polling: Repeatedly checking the status of an operation.

MENTAL MODEL:
- submit(): Start working on this assignment.
- done(): Have you finished yet?
- result(): I need your result now. I'll wait if necessary.

IMPORTANT:
- submit() schedules execution without waiting for completion.
- done() checks completion status without blocking.
- result() blocks if necessary and retrieves the result.
- Calling result() multiple times does not execute the function again.

RELATIONSHIP WITH LANGGRAPH:
Native Python Future objects manage execution and result retrieval.
LangGraph's @task adds persistence and durable execution, allowing
successfully persisted results to be recovered after a failure.
"""

import time
from concurrent.futures import ThreadPoolExecutor


def add(a: int, b: int) -> int:
    print("STARTING add...")

    # Simulate an expensive operation, such as an LLM inference.
    time.sleep(3)

    print("FINISHING add...")
    return a + b


def main():
    # Create a thread pool with one worker thread.
    with ThreadPoolExecutor(max_workers=1) as executor:
        print()

        # Schedule add(7, 8) and immediately receive a Future.
        # The worker executes independently of the main thread.
        future = executor.submit(add, 7, 8)

        # Poll the execution status without blocking on the Future.
        for i in range(5):
            print(f"Second {i}: Completed:", future.done())
            time.sleep(1)

        # Inspect the Future object's current state.
        print("Future:", future)

        # Retrieve the result. Wait only if execution is unfinished.
        print("Result:", future.result())

    # The context manager waits for submitted work before exiting.


if __name__ == "__main__":
    main()