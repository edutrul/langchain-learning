from mcp.server import MCPServer

server = MCPServer("synthetic-support")

# MCP SDK — Automatic conversion
#TextContent(
#    type="text",
#    text="Alpha: download CSV reports."
#)
@server.tool()
def hello() -> str:
    return "Hello World"

server.run(transport="stdio")