import asyncio
import sys
from mcp import Client, StdioServerParameters


async def main():

    # Below is the same as running $ python 05_local_mcp_server.py
    params = StdioServerParameters(
        command=sys.executable,
        args=["05_local_mcp_server_minimalist_hello_world.py"]
    )
    print("params.command ", params.command)
    print("params.args ", params.args)
    print(f"same as running ${params.command} ${params.args}")

    # Launch the server subprocess and establish the MCP connection.
    # Configure the connection.
    async with Client(params) as client:
        result = await client.call_tool("hello", {})
        print(result.content[0].text)


asyncio.run(main())