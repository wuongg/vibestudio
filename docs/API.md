# 🔌 VibeStudio Backend API

Base URL: `http://localhost:8000`

## `GET /api/health`
```json
{"status": "ok"}
```

## `POST /api/build`
Start a new build session.

**Request:**
```json
{ "prompt": "Summarize my Gmail into a daily Slack standup" }
```
**Response:**
```json
{ "session_id": "b8f2a5..." }
```

## `GET /api/stream/{session_id}`  (Server-Sent Events)
Streams `AgentStreamEvent` objects. Each event:
```
event: agent_step
data: {"agent":"PlannerAgent","status":"working","message":"Parsing intent...","payload":null,"timestamp":"..."}
```
Terminates with:
```
event: complete
data: {"session_id":"..."}
```

## `GET /api/download/{filename}`
Returns a zip of the generated project. Filename is `{session_id}.zip`.

## `GET /api/examples`
Returns pre-baked demo prompts for the home page.
```json
[
  {"title": "📮 Slack Standup", "prompt": "..."},
  ...
]
```
