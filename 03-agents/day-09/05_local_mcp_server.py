"""A separate, synthetic, read-only service. The client launches it over stdio.

Run 06_mcp_client.py; do not launch this manually for the normal exercise.
Never print diagnostics to stdout: it carries the MCP protocol.
"""

from mcp.server import MCPServer


server = MCPServer("synthetic-support")


@server.tool()
def lookup_product(product: str) -> str:
    """Read synthetic Alpha or Beta product documentation."""
    notes = {
        "alpha": "Alpha: download CSV reports from the exports screen.",
        "beta": "Beta: reset passwords using an email link.",
    }
    return notes.get(product.lower(), "Unknown synthetic product.")


# Return multiple responses.
# from mcp.types import TextContent
#
# @server.tool()
# def lookup_product(product: str) -> list[TextContent]:
#
#     notes = {
#         "alpha": [
#             "Alpha: download CSV reports.",
#             "Alpha: administrator permissions required."
#         ],
#         "beta": [
#             "Beta: reset passwords.",
#             "Beta: check your email."
#         ]
#     }
#
#     texts = notes.get(product.lower(), ["Unknown product."])
#
#     return [
#         TextContent(type="text", text=text)
#         for text in texts
#     ]

if __name__ == "__main__":
    server.run(transport="stdio")
