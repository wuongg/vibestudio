# 🚢 Spec 05 — DeployAgent

**File:** `backend/agents/deployer.py`
**Model:** `gemini-2.0-flash-exp`
**Job:** Package the validated project + optional Cloud Run deploy.

---

## Input

`GeneratedProject` that has passed CriticAgent.

## Output

```json
{
  "download_url": "/api/download/{session_id}.zip",
  "cloud_run_url": "https://my-agent-xyz-uc.a.run.app",   // optional
  "summary": "Your agent 'slack-standup-summarizer' is ready. 6 files, 342 LOC."
}
```

---

## Steps

1. **Zip the project directory** using Python `zipfile` module
   - Include everything in `./outputs/{session_id}/`
   - Exclude `__pycache__`, `.env`
2. **Save the zip to `./downloads/{session_id}.zip`**
3. **Save agent metadata to the agent_registry MCP** so future users can find it
4. **Optional Cloud Run deploy** — only if `CLOUD_RUN_ENABLED=true` in env:
   - Generate a `Dockerfile` (template below)
   - Run `gcloud run deploy` via subprocess
   - Return the public URL

---

## Dockerfile template

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8080
CMD ["python", "main.py"]
```

---

## Tools

```python
@tool
def create_zip(project_dir: str, output_path: str) -> str:
    """Zip the project. Returns absolute path to the zip."""

@tool
def register_agent(spec: AgentSpec, download_url: str) -> None:
    """Save to the agent_registry MCP for future lookup."""

@tool
def deploy_to_cloud_run(project_dir: str, agent_name: str) -> str:
    """Optional. Returns the public URL. Only called if CLOUD_RUN_ENABLED=true."""
```

---

## System instruction

```
You are the Deploy sub-agent of VibeStudio.

Steps:
1. Zip the project → call `create_zip`
2. Register in the agent registry → call `register_agent`
3. If cloud deploy is enabled AND user opted in, call `deploy_to_cloud_run`

Return a JSON with download_url and (optionally) cloud_run_url.
```

---

## Streaming events

```python
yield {"agent": "DeployAgent", "status": "working", "message": "Zipping 6 files..."}
yield {"agent": "DeployAgent", "status": "working", "message": "Registering agent in VibeStudio library..."}
yield {"agent": "DeployAgent", "status": "done", "message": "Ready to download!", "payload": {"download_url": "..."}}
```
