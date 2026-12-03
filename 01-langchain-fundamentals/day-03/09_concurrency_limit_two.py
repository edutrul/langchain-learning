"""Purpose: your minimal abatch example with a maximum of TWO active operations.

The list still has four inputs. max_concurrency=2 limits simultaneous execution,
not the number of inputs processed and not requests per second.
Run after 08_concurrency_basic.py, before 10_concurrency_comparison.py.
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
    print("=== Warm-up: four inputs, maximum active operations = 2 ===")
    results = await step.abatch(
        ["A", "B", "C", "D"],
        # At most TWO active operations: others wait for an available slot.
        # When either finishes, the next waiting input can start.
        config={"max_concurrency": 2}
    )

    print(results)


asyncio.run(main())

# Verified example output (ordering within ready tasks can vary):
# === Warm-up: four inputs, maximum active operations = 2 ===
# Starting A
# Starting B
# Finished A
# Finished B
# Starting C
# Starting D
# Finished C
# Finished D
# ['A', 'B', 'C', 'D']
# Four 5-second operations, two slots: roughly 10 seconds plus overhead.
# Not a fixed-pair barrier: if B finishes before A, C can start immediately
# while A is still active. Equal waits only make this look like two pairs.
# Your task: change 2 to 1 and predict the start/finish ordering.
