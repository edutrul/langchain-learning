"""Read one allowlisted constitutional provision using the local SPIJ stdio server."""
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from mcp import Client, StdioServerParameters

TOOL = "get_norm_article"


async def fetch(server: str, source: dict) -> dict:
    params = StdioServerParameters(command="node", args=[str(Path(server).resolve())])
    async with asyncio.timeout(40), Client(params) as client:
        definitions = {tool.name: tool for tool in (await client.list_tools()).tools}
        schema = definitions[TOOL].input_schema
        types = {key: value["type"] for key, value in schema["properties"].items()}
        if set(schema["required"]) != {"id", "articulo"} or types != {
            "id": "string", "articulo": "number", "inciso": "number"
        }:
            raise ValueError("Unexpected SPIJ schema")
        item = {"habeas corpus": 1, "amparo": 2}[source["topic"]]
        arguments = {"id": "H682678", "articulo": 200, "inciso": item}
        result = await client.call_tool(TOOL, arguments)
        if result.is_error or len(result.content) != 1:
            raise RuntimeError("SPIJ tool failed")
        data = json.loads(result.content[0].text)
        if (data["found"] is not True or data["source"] != "SPIJ"
                or any(data[key] != value for key, value in arguments.items())):
            raise ValueError("Unexpected provision")
        return {**source, "passage": data["text"], "collector": TOOL,
                "retrieved_at": datetime.now(timezone.utc).isoformat(),
                "retrieval": {"arguments": arguments, "title": data["titulo"]}}
