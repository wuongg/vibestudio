"""
VibeStudio FastAPI backend.

Endpoints:
  POST /api/build            → start a build, returns session_id
  GET  /api/stream/{sid}     → SSE stream of AgentStreamEvent
  GET  /api/download/{sid}.zip → download the generated project
  GET  /api/health           → liveness
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import uuid
from pathlib import Path
from typing import AsyncGenerator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from .agents.root_agent import run_pipeline
from .models import AgentStreamEvent
from .security import redact

load_dotenv()

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("vibestudio")

app = FastAPI(title="VibeStudio", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DOWNLOADS_DIR = Path(os.getenv("DOWNLOADS_DIR", "./downloads")).resolve()
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

# ── in-memory session store ─────────────────────────────────
_sessions: dict[str, dict] = {}  # session_id -> {"prompt": str, "queue": asyncio.Queue}


class BuildRequest(BaseModel):
    prompt: str


class BuildResponse(BaseModel):
    session_id: str


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/build", response_model=BuildResponse)
async def build(req: BuildRequest):
    session_id = str(uuid.uuid4())
    queue: asyncio.Queue = asyncio.Queue()
    _sessions[session_id] = {"prompt": req.prompt, "queue": queue, "done": False}

    async def producer():
        try:
            async for event in run_pipeline(req.prompt, session_id=session_id):
                await queue.put(event)
        except Exception as e:
            logger.exception("Pipeline error")
            await queue.put(AgentStreamEvent(
                agent="RootAgent", status="error",
                message=redact(f"Internal error: {e}"),
            ))
        finally:
            _sessions[session_id]["done"] = True
            await queue.put(None)  # sentinel

    asyncio.create_task(producer())
    return BuildResponse(session_id=session_id)


@app.get("/api/stream/{session_id}")
async def stream(session_id: str):
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="unknown session")

    queue: asyncio.Queue = _sessions[session_id]["queue"]

    async def event_generator() -> AsyncGenerator[dict, None]:
        while True:
            item = await queue.get()
            if item is None:
                yield {"event": "complete", "data": json.dumps({"session_id": session_id})}
                return
            yield {
                "event": "agent_step",
                "data": item.json(),
            }

    return EventSourceResponse(event_generator())


@app.get("/api/download/{filename}")
async def download(filename: str):
    # sanitize
    safe = Path(filename).name  # strips any path
    p = DOWNLOADS_DIR / safe
    if not p.exists() or not p.is_file():
        raise HTTPException(status_code=404, detail="not found")
    return FileResponse(str(p), media_type="application/zip", filename=safe)


@app.get("/api/examples")
async def examples():
    """Return pre-baked demo prompts for the home page."""
    return [
        {"title": "📮 Slack Standup", "prompt": "Summarize my Gmail into a daily Slack standup"},
        {"title": "💰 Finance Auditor", "prompt": "Categorize my expenses from a CSV and flag anomalies"},
        {"title": "📚 Research Companion", "prompt": "Find and summarize the top 5 AI papers on arxiv this week"},
        {"title": "🗓️ Meeting Prep", "prompt": "Read my calendar and draft prep notes for each meeting today"},
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
