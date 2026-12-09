from mcp.server import MCPServer

server = MCPServer("synthetic-support")

server.run(transport="stdio")