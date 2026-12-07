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


if __name__ == "__main__":
    server.run(transport="stdio")
