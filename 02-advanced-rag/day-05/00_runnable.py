import os

# Keep inference local and cloud tracing disabled.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.runnables import (
    RunnableLambda,
    RunnableParallel,
)


def hello(name):
    return f"Hello {name}"


def goodbye(name):
    return f"Goodbye {name}"


parallel = RunnableParallel(
    first=RunnableLambda(hello),
    second=RunnableLambda(goodbye)
)

result = parallel.invoke("Eduardo")

print(result)