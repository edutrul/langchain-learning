"""Purpose: your minimal abatch warm-up, without an explicit concurrency cap.

For this standalone call, the four asynchronous waits can overlap. Follow this
with 09_concurrency_limit_two.py, then 10_concurrency_comparison.py.
No model or service is used. Each local simulated operation waits 5 seconds.
"""

import asyncio
from langchain_core.runnables import RunnableLambda


async def helloAsync(name):
    print(f"Starting {name}")
    await asyncio.sleep(5)
    print(f"Finished {name}")
    return name


step = RunnableLambda(helloAsync)


async def main():
    print("=== Warm-up: four inputs, no explicit concurrency limit ===")
    # No max_concurrency is provided here. All four waits can be active.
    # This is not a global guarantee that every provider supports unlimited work.
    results = await step.abatch(
        ["A", "B", "C", "D"]
    )

    print(results)


asyncio.run(main())

# Verified example output (completion order can vary):
# === Warm-up: four inputs, no explicit concurrency limit ===
# Starting A
# Starting B
# Starting C
# Starting D
# Finished A
# Finished B
# Finished C
# Finished D
# ['A', 'B', 'C', 'D']
# All waits overlap: roughly 5 seconds, plus scheduling/framework overhead.
