"""DeployAgent — zips the validated project + optional Cloud Run deploy."""
from __future__ import annotations

import os
import json
import shutil
import zipfile
from pathlib import Path
from typing import Optional

from google.adk import Agent
from .tool_compat import tool

from ..models import AgentSpec, GeneratedProject, DeployResult
from ..config import GEMINI_FLASH_MODEL
from .prompts import DEPLOYER_PROMPT


DOWNLOADS_DIR = Path(os.getenv("DOWNLOADS_DIR", "./downloads")).resolve()
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)


def _write_project(project: GeneratedProject, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    for fname, contents in project.files.items():
        fp = dest / fname
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(contents, encoding="utf-8")
    return dest


def _zip_project(project_dir: Path, out_zip: Path) -> Path:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in project_dir.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts and p.name != ".env":
                zf.write(p, p.relative_to(project_dir))
    return out_zip


@tool
def create_zip(session_id: str, project_json: str) -> str:
    """Materialise the project to disk and zip it. Returns a download URL path."""
    project = GeneratedProject.parse_raw(project_json)
    workdir = DOWNLOADS_DIR / session_id
    _write_project(project, workdir)
    zpath = DOWNLOADS_DIR / f"{session_id}.zip"
    _zip_project(workdir, zpath)
    return f"/api/download/{session_id}.zip"


@tool
def register_agent(spec_json: str, download_url: str) -> str:
    """Persist to the agent registry JSONL (also updated via the MCP server)."""
    from pathlib import Path
    reg = Path(__file__).parent.parent / "data" / "agent_registry.jsonl"
    import uuid
    from datetime import datetime, timezone
    rec = {
        "id": str(uuid.uuid4()),
        "name": json.loads(spec_json).get("name", "unnamed"),
        "spec": json.loads(spec_json),
        "download_url": download_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    with reg.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    return json.dumps(rec)


deployer_agent = Agent(
    name="DeployAgent",
    model=GEMINI_FLASH_MODEL,
    instruction=DEPLOYER_PROMPT,
    tools=[create_zip, register_agent],
)


def deploy_project(session_id: str, project: GeneratedProject, spec: AgentSpec) -> DeployResult:
    """Deterministic path used by orchestrator."""
    workdir = DOWNLOADS_DIR / session_id
    _write_project(project, workdir)
    zpath = DOWNLOADS_DIR / f"{session_id}.zip"
    _zip_project(workdir, zpath)
    download_url = f"/api/download/{session_id}.zip"
    # register
    import uuid, datetime
    reg = Path(__file__).parent.parent / "data" / "agent_registry.jsonl"
    rec = {
        "id": str(uuid.uuid4()),
        "name": spec.name,
        "spec": json.loads(spec.json()),
        "download_url": download_url,
        "created_at": datetime.datetime.utcnow().isoformat() + "Z",
    }
    with reg.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    summary = f"Your agent '{spec.name}' is ready. {len(project.files)} files, {sum(len(c.splitlines()) for c in project.files.values())} LOC."
    return DeployResult(download_url=download_url, cloud_run_url=None, summary=summary)
