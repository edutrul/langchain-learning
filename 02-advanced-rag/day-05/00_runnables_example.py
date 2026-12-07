
"""
Objective: Compare three ways of composing Runnables.

- Pipe operator (|)
- Pipe method (.pipe())
- Direct RunnableSequence instantiation
"""

import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.runnables import (
    RunnableLambda,
    RunnableSequence
)


def add_one(x):
    return x + 1


def multiply_two(x):
    return x * 2


def add_two(x):
    return x + 2


# CASE 1: PIPE OPERATOR (|)
# Uses Python's __or__() special method.

print("\n=== CASE 1: PIPE OPERATOR ===")

chain = (
    RunnableLambda(add_one)
    | RunnableLambda(multiply_two)
    | RunnableLambda(add_two)
)

print("Type:", type(chain).__name__)
print("Steps:", chain.steps)
print("Result:", chain.invoke(5))


# CASE 2: PIPE METHOD (.pipe())
# Explicit method composition.

print("\n=== CASE 2: PIPE METHOD ===")

chain = RunnableLambda(add_one).pipe(
    RunnableLambda(multiply_two),
    RunnableLambda(add_two)
)

print("Type:", type(chain).__name__)
print("Steps:", chain.steps)
print("Result:", chain.invoke(5))


# CASE 3: RUNNABLE SEQUENCE
# Direct instantiation.

print("\n=== CASE 3: RUNNABLE SEQUENCE ===")

chain = RunnableSequence(
    RunnableLambda(add_one),
    RunnableLambda(multiply_two),
    RunnableLambda(add_two)
)

print("Type:", type(chain).__name__)
print("Steps:", chain.steps)
print("Result:", chain.invoke(5))


# Expected output for all three cases:
#
# Type: RunnableSequence
# Steps: [
#     RunnableLambda(add_one),
#     RunnableLambda(multiply_two),
#     RunnableLambda(add_two)
# ]
# Result: 14
#
# All three approaches build the same sequential pipeline.
