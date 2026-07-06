# 🗂️ Spec 06 — Agent Registry MCP Server

**File:** `backend/mcp_servers/agent_registry_server.py`
**Protocol:** MCP over stdio
**Job:** Custom MCP server that stores + retrieves every agent VibeStudio has ever built.

**Why this matters for judges:** demonstrates we can *build* MCP servers, not just consume them.

---

## Storage

Simple JSONL file at `backend/data/agent_registry.jsonl`. One agent per line.

Schema:
```json
{"id": "uuid", "name": "slack-standup", "spec": {...}, "download_url": "...", "created_at": "2026-07-06T..."}
```

For semantic search: build an in-memory `sentence-transformers` index at startup (all-MiniLM-L6-v2).

---

## MCP tools exposed

```python
{
  "list_agents": {
    "description": "List all agents built by VibeStudio",
    "input_schema": {"type": "object", "properties": {"limit": {"type": "integer", "default": 20}}}
  },
  "get_agent": {
    "description": "Get an agent by ID",
    "input_schema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}
  },
  "save_agent": {
    "description": "Persist an agent spec + download URL",
    "input_schema": {
      "type": "object",
      "properties": {
        "spec": {"type": "object"},
        "download_url": {"type": "string"}
      },
      "required": ["spec", "download_url"]
    }
  },
  "search_agents": {
    "description": "Semantic search over agents by natural-language query",
    "input_schema": {"type": "object", "properties": {"query": {"type": "string"}, "top_k": {"type": "integer", "default": 5}}, "required": ["query"]}
  },
  "list_available_mcps": {
    "description": "Return the seed MCP registry (see backend/data/mcp_registry.json)",
    "input_schema": {"type": "object", "properties": {}}
  }
}
```

---

## Implementation skeleton

```python
# backend/mcp_servers/agent_registry_server.py
"""Custom MCP server for VibeStudio agent registry."""
import asyncio
import json
from pathlib import Path
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

DATA_FILE = Path(__file__).parent.parent / "data" / "agent_registry.jsonl"
MCP_SEED = Path(__file__).parent.parent / "data" / "mcp_registry.json"

server = Server("vibestudio-agent-registry")

@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(name="list_agents", description="...", inputSchema={...}),
        # ... 4 more
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "list_agents":
        return _list_agents(arguments.get("limit", 20))
    if name == "search_agents":
        return _search(arguments["query"], arguments.get("top_k", 5))
    # ...

def _list_agents(limit):
    lines = DATA_FILE.read_text().splitlines()[-limit:] if DATA_FILE.exists() else []
    return [types.TextContent(type="text", text="\n".join(lines))]

# ... implement _search with sentence-transformers, _save, _get, _list_mcps

async def main():
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

---

## How VibeStudio backend consumes it

```python
# backend/agents/root_agent.py
from google.adk.tools.mcp_toolset import MCPToolset, StdioServerParameters

registry_mcp = MCPToolset(
    connection_params=StdioServerParameters(
        command="python",
        args=["-m", "backend.mcp_servers.agent_registry_server"],
    ),
)
```

Then attach `registry_mcp` as a tool set on any sub-agent that needs registry access.

---

## Testing

```bash
# Manual test with mcp-cli
mcp-cli call --server "python -m backend.mcp_servers.agent_registry_server" \
             --tool list_agents --args '{}'
```
