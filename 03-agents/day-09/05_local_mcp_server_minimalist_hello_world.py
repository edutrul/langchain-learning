from mcp.server import MCPServer

server = MCPServer("synthetic-support")

@server.tool()
def hello() -> str:
    return "Hello World"

server.run(transport="stdio")