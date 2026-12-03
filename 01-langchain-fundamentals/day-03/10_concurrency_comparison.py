"""Purpose: limit how many independent async operations run at once.

After the two warm-ups, compare a sequential loop, abatch with 1 and with 2.
Case 3 has a maximum of TWO active operations, visible in the peak counter.
All work is simulated with local asyncio.sleep. No LLM or network is involved.
Start/finish messages and the peak active count make overlap visible.
"""

import asyncio

from langchain_core.runnables import RunnableLambda

# Different waits make completion order differ from input order with limit 2.
delays = {"A": 0.4, "B": 0.1, "C": 0.1, "D": 0.1}
# Teaching instrumentation for ONE event loop, reset between completed cases.
# These globals are not a production counter for threads or multiple requests.
active_requests = 0
peak_active_requests = 0


async def simulated_request(name: str) -> str:
    """Wait for this input's delay, returning str. Track active operations."""
    global active_requests, peak_active_requests
    active_requests += 1
    peak_active_requests = max(peak_active_requests, active_requests)
    print(f"START {name} | active={active_requests}")
    try:
        await asyncio.sleep(delays[name])
        return f"Result {name}"
    finally:
        # finally runs on success or cancellation/error, keeping the count right.
        active_requests -= 1
        print(f"FINISH {name} | active={active_requests}")


step = RunnableLambda(simulated_request)
inputs = ["A", "B", "C", "D"]


async def run_case(label: str, limit: int | None) -> None:
    """Run one complete case. None selects our explicit sequential loop."""
    global active_requests, peak_active_requests
    active_requests = 0
    peak_active_requests = 0
    print(label)
    if limit is None:
        results = []
        for name in inputs:
            # Wait for this operation before even starting the next one.
            results.append(await step.ainvoke(name))
    else:
        # abatch applies the same Runnable to each item asynchronously.
        # Input: list[str]. Awaited output: list[str], in INPUT order.
        results = await step.abatch(inputs, config={"max_concurrency": limit})
    print("Results in input order:", results)
    print("Peak active operations:", peak_active_requests)
    print("Active after completion:", active_requests)


async def main() -> None:
    """Run comparisons sequentially, with no overlap between the cases."""
    await run_case("=== Case 1: sequential await loop ===", limit=None)
    print("----")
    await run_case("=== Case 2: abatch with max_concurrency=1 ===", limit=1)
    print("----")
    await run_case("=== Case 3: abatch with max_concurrency=2 ===", limit=2)


if __name__ == "__main__":
    asyncio.run(main())

# max_concurrency limits ACTIVE operations, not the total number of inputs.
# It does not limit requests per second or guarantee service-side parallelism.
# With 2, when one operation finishes, the next waiting input can start.
# A may finish after B/C/D, but the returned results still follow A/B/C/D order.
# Your task: change Case 3's limit to 3, then 4. Predict the peak each time.
# Restore 2 and give every input delay 0.1. Can completion log order vary?

# Verified output summary:
# Case 1: peak active operations = 1. Case 2: peak active operations = 1.
# Case 3: peak active operations = 2. Active after completion = 0 in all cases.
# All return: ['Result A', 'Result B', 'Result C', 'Result D'].
# Observed Case 3 log (scheduling-dependent ordering can vary):
# START A | active=1
# START B | active=2
# FINISH B | active=1
# START C | active=2
# FINISH C | active=1
# START D | active=2
# FINISH D | active=1
# FINISH A | active=0
