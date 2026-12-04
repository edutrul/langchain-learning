import asyncio
import time

from langchain_core.runnables import RunnableLambda
from langchain_core.rate_limiters import InMemoryRateLimiter


# CONFIG 1: REQUEST INTERVAL
#
# How frequently is a new permission generated?
#
# 0.1 = One new permission every 0.1 seconds
# 0.5 = One new permission every 0.5 seconds
# 1   = One new permission every 1 second
# 2   = One new permission every 2 seconds
# 5   = One new permission every 5 seconds
#
# LangChain expects frequency, so we divide:
# requests_per_second = 1 / interval_in_seconds

interval_in_seconds = 1


# CONFIG 2: CHECK INTERVAL
#
# How frequently should a waiting coroutine check
# whether a permission is available?
#
# 0.1 = Check every 0.1 seconds
# 0.5 = Check every 0.5 seconds
# 1   = Check every 1 second
# 2   = Check every 2 seconds
#
# Smaller value = More frequent checks, more responsive.
# Larger value  = Fewer checks, potentially longer waits.
#
# Default: 0.1 seconds.

check_interval_in_seconds = 2


# CONFIG 3: BUCKET SIZE
#
# How many UNUSED permissions can we accumulate?
#
# 1 = Store a maximum of 1 permission.
# 2 = Store a maximum of 2 permissions.
# 3 = Store a maximum of 3 permissions.
#
# Each successful aacquire() consumes ONE permission.
#
# Example with 3 accumulated permissions:
#
# A calls aacquire(): 3 -> 2 permissions
# B calls aacquire(): 2 -> 1 permission
# C calls aacquire(): 1 -> 0 permissions
# D calls aacquire(): waits for a new permission
#
# Permissions are replenished by TIME, not by
# finishing requests.
#
# This is NOT max_concurrency.
# More than 3 requests can be running simultaneously.
#
# Default: 1.

bucket_size = 1


rate_limiter = InMemoryRateLimiter(
    requests_per_second=1 / interval_in_seconds,
    check_every_n_seconds=check_interval_in_seconds,
    max_bucket_size=bucket_size
)


start_time = time.perf_counter()


def log(message):
    # Display elapsed seconds to observe the execution.
    elapsed = time.perf_counter() - start_time
    print(f"[{elapsed:.2f}s] {message}")


async def helloAsync(name):

    log(f"{name} is asking for permission")

    # ACQUIRE = obtain / adquirir.
    #
    # Request and consume ONE permission from the bucket.
    #
    # If a permission is available:
    #   Consume it and continue immediately.
    #
    # If no permission is available:
    #   Suspend this coroutine.
    #   Wait for check_interval_in_seconds.
    #   Check again.
    #
    # Other coroutines can execute while waiting.

    await rate_limiter.aacquire()

    log(f"Starting {name}")

    # Simulate an HTTP request taking 5 seconds.
    await asyncio.sleep(5)

    log(f"Finished {name}")

    # Finishing does NOT return the consumed permission.
    return name


step = RunnableLambda(helloAsync)


async def main():

    # Initialize the limiter's internal clock.
    # blocking=False means do not wait for permission.
    await rate_limiter.aacquire(blocking=False)

    # The bucket initially starts empty.
    #
    # Wait 4 seconds before submitting requests.
    # This allows 3 unused permissions to accumulate.

    log("Filling the bucket...")
    await asyncio.sleep(4)

    log("Submitting A, B, C and D")

    results = await step.abatch(
        ["A", "B", "C", "D"]
    )

    print(results)


asyncio.run(main())