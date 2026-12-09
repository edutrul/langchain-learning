import asyncio
import sys
from mcp import Client, StdioServerParameters


async def main():

    # Below is the same as running $ python 05_local_mcp_server.py
    params = StdioServerParameters(
        command=sys.executable,
        args=["05_local_mcp_server_minimalist.py"]
    )
    print("params.command ", params.command)
    print("params.args ", params.args)
    print(f"same as running ${params.command} ${params.args}")

    # Launch the server subprocess and establish the MCP connection.
    # Configure the connection.
    async with Client(params) as client:
        result = await client.list_tools()
        # returns [] as no tools available.
        print(result.tools)


asyncio.run(main())