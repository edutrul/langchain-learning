"""Compare an ordinary function with a LangChain tool. No LLM required."""

import json
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain.tools import tool
from pydantic import ValidationError


def add_native(a: int, b: int) -> int:
    return a + b


@tool
def add(a: int, b: int) -> int:
    """Add two integers. Use this tool for exact addition."""
    return a + b

@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers. Use this tool for exact multiplication."""
    return a * b


def main():
    print("Native function:", add_native(2, 3))
    print("Tool add:", add.invoke({"a": 2, "b": 3}))
    print("Tool multiple:", multiply.invoke({"a": 2, "b": 3}))
    # @tool builds an object with a name, description, argument schema and invoke.
    print("For the add tool")
    print("Name:", add.name)
    print("Description:", add.description)

    print()
    print("For the multiply tool")
    print("Name:", multiply.name)
    print("Description:", multiply.description)
    # print("Schema:", json.dumps(multiply.args_schema.model_json_schema(), indent=2))
    try:
        add.invoke({"a": "not a number", "b": 3})
    except ValidationError:
        print("Invalid arguments rejected before addition.")


if __name__ == "__main__":
    main()
