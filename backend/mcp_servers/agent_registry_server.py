"""
Custom MCP server: VibeStudio Agent Registry.

Exposes 5 tools:
  - list_agents(limit=20)          → recent agents built
  - get_agent(id)                  → fetch by ID
  - save_agent(spec, download_url) → persist to JSONL
  - search_agents(query, top_k=5)  → semantic search
  - list_available_mcps()          → return seed MCP registry

Storage: backend/data/agent_registry.jsonl
Embeddings: sentence-transformers all-MiniLM-L6-v2, in-memory rebuild on startup.

Run standalone:
    python -m backend.mcp_servers.agent_registry_server
"""
from __future__ import annotations

import asyncio
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
import logging

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

logger = logging.getLogger("agent_registry_mcp")

DATA_DIR = Path(__file__).parent.parent / "data"
AGENTS_FILE = DATA_DIR / "agent_registry.jsonl"
MCP_SEED = DATA_DIR / "mcp_registry.json"

server = Server("vibestudio-agent-registry")

# ── in-memory index ────────────────────────────────────────────
_embed_model = None
_index: list[tuple[dict, "any"]] = []   # (record, embedding-or-None)


def _load_agents() -> list[dict]:
    if not AGENTS_FILE.exists():
        return []
    out = []
    for line in AGENTS_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _embed_model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as e:
            logger.warning(f"Embeddings unavailable ({e}); falling back to substring search")
            _embed_model = False
    return _embed_model


def _rebuild_index():
    global _index
    _index = []
    agents = _load_agents()
    model = _get_embed_model()
    if model and model is not False:
        texts = [f"{a.get('name','')} {a.get('spec',{}).get('description','')}" for a in agents]
        embs = model.encode(texts, normalize_embeddings=True) if texts else []
        _index = list(zip(agents, embs))
    else:
        _index = [(a, None) for a in agents]


def _semantic_search(query: str, top_k: int = 5) -> list[dict]:
    if not _index:
        _rebuild_index()
    model = _get_embed_model()
    if model and model is not False and _index and _index[0][1] is not None:
        import numpy as np
        q = model.encode([query], normalize_embeddings=True)[0]
        scores = [(rec, float(np.dot(q, emb))) for rec, emb in _index]
        scores.sort(key=lambda x: -x[1])
        return [rec for rec, _ in scores[:top_k]]
    # substring fallback
    q = query.lower()
    return [rec for rec, _ in _index if q in json.dumps(rec).lower()][:top_k]


def _save_agent(spec: dict, download_url: str) -> dict:
    rec = {
        "id": str(uuid.uuid4()),
        "name": spec.get("name", "unnamed"),
        "spec": spec,
        "download_url": download_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    AGENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with AGENTS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    _rebuild_index()
    return rec


def _load_mcp_seed() -> list[dict]:
    if MCP_SEED.exists():
        return json.loads(MCP_SEED.read_text(encoding="utf-8"))
    return []


# ── MCP protocol handlers ─────────────────────────────────────
@server.list_tools()
async def _list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="list_agents",
            description="List recent agents built by VibeStudio.",
            inputSchema={
                "type": "object",
                "properties": {"limit": {"type": "integer", "default": 20}},
            },
        ),
        types.Tool(
            name="get_agent",
            description="Fetch a stored agent by ID.",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "string"}},
                "required": ["id"],
            },
        ),
        types.Tool(
            name="save_agent",
            description="Persist a new agent spec + its download URL.",
            inputSchema={
                "type": "object",
                "properties": {
                    "spec": {"type": "object"},
                    "download_url": {"type": "string"},
                },
                "required": ["spec", "download_url"],
            },
        ),
        types.Tool(
            name="search_agents",
            description="Semantic search across stored agents.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "top_k": {"type": "integer", "default": 5},
                },
                "required": ["query"],
            },
        ),
        types.Tool(
            name="list_available_mcps",
            description="Return the seed catalogue of known MCP servers.",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


def _text(payload) -> list[types.TextContent]:
    return [types.TextContent(type="text", text=json.dumps(payload, indent=2, default=str))]


@server.call_tool()
async def _call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    args = arguments or {}
    if name == "list_agents":
        limit = int(args.get("limit", 20))
        return _text(_load_agents()[-limit:])
    if name == "get_agent":
        target = args.get("id")
        for a in _load_agents():
            if a.get("id") == target:
                return _text(a)
        return _text({"error": "not found"})
    if name == "save_agent":
        rec = _save_agent(args["spec"], args["download_url"])
        return _text(rec)
    if name == "search_agents":
        return _text(_semantic_search(args["query"], int(args.get("top_k", 5))))
    if name == "list_available_mcps":
        return _text(_load_mcp_seed())
    return _text({"error": f"unknown tool: {name}"})


async def main():
    _rebuild_index()
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
