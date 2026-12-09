import asyncio
import sys
from mcp import Client, StdioServerParameters


async def main():

    # Below is the same as running $ python 05_local_mcp_server.py
    params = StdioServerParameters(
        command=sys.executable,
        args=["05_local_mcp_server.py"]
    )
    print("params.command ", params.command)
    print("params.args ", params.args)
    print(f"same as running ${params.command} ${params.args}")

    # Launch the server subprocess and establish the MCP connection.
    # Configure the connection.
    async with Client(params) as client:

        # Discover available capabilities.
        tools = await client.list_tools()
        print("Tools:", tools)

        product = input("Enter product: ")
        # Request tool execution.
        result = await client.call_tool(
            "lookup_product",
            {"product": product}
        )
        print("result:", result)
        print("Result.content:", result.content)


asyncio.run(main())