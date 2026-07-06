# 📐 VibeStudio — Master Project Spec

> **This is the single source of truth for Cursor / any AI coder building VibeStudio.**
> Read this file first. Every other spec file expands on a section here.

---

## 🎯 1. What we are building

VibeStudio is a **meta-agent web app** that turns natural-language requests into fully working multi-agent systems built on Google's **Agent Development Kit (ADK)**.

**One-sentence pitch:** *"Vibe code your own AI agents."*

**Target user:** developers, hackathon participants, students who just finished the 5-Day AI Agents course and want to ship an agent without boilerplate.

---

## 🏗️ 2. System architecture (bird's-eye view)

```
┌──────────────────────────────────────────────────────────────┐
│                       FRONTEND (Next.js)                     │
│  Chat UI  •  Live agent stream  •  Code preview  •  Download │
└──────────────┬───────────────────────────────────────────────┘
               │  WebSocket / SSE
┌──────────────▼───────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                       │
│                                                              │
│   ┌────────────────────────────────────────────────────┐    │
│   │        VibeStudioAgent (root orchestrator)         │    │
│   │                    (ADK Agent)                     │    │
│   └───┬───────┬────────┬────────┬────────┬─────────────┘    │
│       │       │        │        │        │                  │
│   ┌───▼──┐ ┌──▼───┐ ┌──▼──┐ ┌──▼──┐ ┌───▼──┐               │
│   │Plan  │ │Arch  │ │Code │ │Crit │ │Deploy│  ← 5 sub-agents│
│   │ner   │ │itect │ │r    │ │ic   │ │      │               │
│   └──────┘ └──────┘ └─────┘ └──────┘ └──────┘               │
│                                                              │
│   Skills:  code_gen • sandbox_test • spec_validate           │
│                                                              │
│   MCP Servers:                                               │
│     • agent_registry (custom, this repo)                     │
│     • filesystem (official)                                  │
│                                                              │
│   Security layer: PromptGuard • Sandbox • SecretRedactor     │
└──────────────────────────────────────────────────────────────┘
```

---

## 🧩 3. Components (must implement all)

### 3.1 Backend agents (`backend/agents/`)

| # | File | Class | Job |
|---|---|---|---|
| 1 | `root_agent.py` | `VibeStudioAgent` | Orchestrates the 5 specialists; ADK `Agent` with `sub_agents=[...]` |
| 2 | `planner.py` | `PlannerAgent` | Parses user request → structured `AgentSpec` (JSON) |
| 3 | `architect.py` | `ArchitectAgent` | Picks topology, chooses MCP servers, defines tools |
| 4 | `coder.py` | `CoderAgent` | Writes runnable ADK Python files |
| 5 | `critic.py` | `CriticAgent` | Runs generated code in sandbox, validates behaviour |
| 6 | `deployer.py` | `DeployAgent` | Zips folder + optional Cloud Run deploy |

Each spec file (01–05) has exact prompts, tool signatures, and output schemas.

### 3.2 Skills (`backend/skills/`)

| File | Function | Used by |
|---|---|---|
| `code_generation.py` | `generate_adk_code(spec) -> dict[filename, content]` | CoderAgent |
| `sandbox_test.py` | `run_in_sandbox(files, test_prompt) -> TestReport` | CriticAgent |
| `spec_validation.py` | `validate_spec(spec) -> list[Issue]` | PlannerAgent |

### 3.3 MCP servers (`backend/mcp_servers/`)

- **`agent_registry_server.py`** — custom MCP that stores every agent ever built. Exposes tools: `list_agents`, `get_agent_by_id`, `save_agent`, `search_agents`. Runs as a subprocess over stdio.
- **`filesystem`** — official `@modelcontextprotocol/server-filesystem`, used by CoderAgent to write generated files.

### 3.4 Security (`backend/security/`)

- **`prompt_guard.py`** — blocks jailbreaks in user input (regex + LLM classifier)
- **`sandbox.py`** — runs generated code in a subprocess with resource limits (`resource.setrlimit`, no network, 30-sec timeout)
- **`secret_redactor.py`** — scrubs API keys, tokens from logs before streaming to UI
- **`allowlist.py`** — only whitelisted MCP tools can be attached to generated agents

### 3.5 Frontend (`frontend/`)

Next.js 14 (App Router) + Tailwind + shadcn/ui. Three panels:
- **Left:** Chat input, request history
- **Center:** Live agent stream (colored per sub-agent)
- **Right:** Code preview (Monaco Editor) + Download button

Spec details in `specs/07_frontend.md`.

---

## 🔗 4. API contract (frontend ↔ backend)

### `POST /api/build`
```json
Request:  { "prompt": "Build me a Slack standup summarizer" }
Response: { "session_id": "uuid" }
```

### `GET /api/stream/{session_id}` (SSE)
```
event: agent_step
data: {"agent":"PlannerAgent","status":"working","message":"Parsing intent..."}

event: agent_step
data: {"agent":"CoderAgent","status":"working","message":"Writing agent.py (127 lines)","code_diff":"..."}

event: complete
data: {"download_url":"/api/download/uuid.zip","summary":"..."}
```

### `GET /api/download/{session_id}.zip`
Returns the packaged agent folder.

Full OpenAPI in `docs/API.md`.

---

## 🗃️ 5. Data models (Pydantic)

```python
# backend/models.py

class AgentSpec(BaseModel):
    """Output of PlannerAgent — a structured plan."""
    name: str
    description: str
    goal: str
    user_inputs: list[str]
    required_tools: list[str]      # e.g. ["gmail_read", "slack_post"]
    required_mcps: list[str]       # e.g. ["gmail-mcp", "slack-mcp"]
    sub_agents: list[SubAgentSpec] # from ArchitectAgent
    security_notes: list[str]

class SubAgentSpec(BaseModel):
    name: str
    role: str
    instruction: str               # system prompt
    tools: list[str]

class GeneratedProject(BaseModel):
    """Output of CoderAgent."""
    files: dict[str, str]          # filename -> content
    entrypoint: str
    requirements: list[str]

class TestReport(BaseModel):
    """Output of CriticAgent."""
    passed: bool
    checks: list[Check]
    errors: list[str]
    suggestions: list[str]
```

---

## 📁 6. Filesystem layout of a **generated** agent

Every VibeStudio-generated project is dropped into `./outputs/{session_id}/`:

```
{agent-name}/
├── README.md
├── requirements.txt
├── .env.example
├── main.py                  ← entrypoint using ADK Runner
├── agent.py                 ← ADK Agent definition
├── tools.py                 ← @tool decorated functions
└── tests/
    └── test_agent.py        ← smoke test
```

The **CoderAgent** produces this exact layout every time.

---

## 🛠️ 7. Tech stack (locked)

| Layer | Choice | Why |
|---|---|---|
| Agent framework | **google-adk** (Agent Development Kit) | Required by course |
| LLM | **Gemini 2.0 Flash** for sub-agents, **Gemini 2.5 Pro** for CoderAgent | Speed vs quality |
| Backend | **FastAPI** + **uvicorn** | Async streaming, easy SSE |
| Frontend | **Next.js 14** (App Router), **Tailwind**, **shadcn/ui**, **Monaco** | Fast to build, looks pro |
| Streaming | **SSE** (server-sent events) | Simpler than WebSockets, fine for one-way |
| MCP | **mcp** Python SDK | Official |
| Sandbox | **subprocess** with `resource` limits + `/tmp` chroot-like dir | No Docker needed |
| Deploy demo | **Cloud Run** or **Vercel + Fly.io** | Free tier |

---

## 🚦 8. Build order (for Cursor — DO NOT SKIP)

Build in this exact order. Each step is a self-contained module; test before moving on.

1. **`backend/models.py`** — all Pydantic models (spec 00, section 5)
2. **`backend/security/`** — all 4 security modules (spec 08)
3. **`backend/skills/`** — 3 skill modules (spec files reference)
4. **`backend/mcp_servers/agent_registry_server.py`** — custom MCP (spec 06)
5. **`backend/agents/planner.py`** (spec 01)
6. **`backend/agents/architect.py`** (spec 02)
7. **`backend/agents/coder.py`** (spec 03)
8. **`backend/agents/critic.py`** (spec 04)
9. **`backend/agents/deployer.py`** (spec 05)
10. **`backend/agents/root_agent.py`** — wires 1-9 together
11. **`backend/main.py`** — FastAPI app with SSE
12. **`frontend/`** — full Next.js app (spec 07)
13. **`examples/`** — pre-baked demo requests + expected outputs
14. **Deploy scripts** in `scripts/`
15. **Record demo video** using `docs/DEMO_SCRIPT.md`

---

## ✅ 9. Definition of Done

- [ ] `docker compose up` (or `./scripts/dev.sh`) launches the full stack
- [ ] User can submit a prompt and see 5 sub-agents stream progress
- [ ] A downloadable zip contains a runnable ADK agent
- [ ] The generated agent actually works when run: `python main.py`
- [ ] All 4 security modules are exercised in the happy path
- [ ] 3 pre-baked demo prompts work end-to-end (in `examples/`)
- [ ] 5-minute video recorded and uploaded to YouTube (unlisted OK)
- [ ] `docs/WRITEUP.md` finalized (< 2500 words)
- [ ] Public GitHub repo pushed

---

## 🎬 10. Demo prompts (must all work end-to-end)

These go in `examples/` as pre-recorded runs to guarantee the video works:

1. **"Build a Gmail-to-Slack daily standup summarizer"** — 3 sub-agents, uses filesystem + hypothetical gmail/slack MCPs
2. **"Build a personal finance agent that categorizes my expenses from a CSV"** — 2 sub-agents, uses filesystem MCP
3. **"Build a research agent that finds and summarizes arxiv papers"** — 2 sub-agents, uses a fetch tool

Full expected outputs pre-generated in `examples/*/expected_output/`.

---

## 📚 11. Where to find each detail

| Question | Read |
|---|---|
| How does PlannerAgent parse intent? | `specs/01_planner_agent.md` |
| Exact prompt for CoderAgent? | `specs/03_coder_agent.md` |
| How is the sandbox implemented? | `specs/08_security.md` |
| What does the UI look like? | `specs/07_frontend.md` |
| MCP registry tool signatures? | `specs/06_mcp_registry_server.md` |
| 5-min video script? | `docs/DEMO_SCRIPT.md` |
| Kaggle writeup draft? | `docs/WRITEUP.md` |

---

**END OF MASTER SPEC. Now proceed to `specs/01_planner_agent.md`.**
