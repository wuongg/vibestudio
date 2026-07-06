# 🎨 VibeStudio — The Agent that Builds Agents

> **Vibe code AI agents from natural language.** Describe what you want, watch VibeStudio build, test, and deploy a working multi-agent system for you — no boilerplate, no config files, just vibes.

**Kaggle Capstone Submission — Freestyle Track**
Course: 5-Day AI Agents: Intensive Vibe Coding Course With Google (2026)

---

## 🚀 The Big Idea

Building an AI agent today still requires:
- Writing 200+ lines of ADK boilerplate
- Manually wiring tools and MCP servers
- Debugging prompts in loops
- Deploying to a runtime

**VibeStudio** is a **meta-agent** — an agent whose job is to build other agents.

You type: *"Build me an agent that reads my Gmail, summarizes daily standups, and posts them to Slack."*

VibeStudio's multi-agent system will:
1. 🧠 **PlannerAgent** decomposes the request into a spec
2. 🏗️ **ArchitectAgent** designs the multi-agent topology + picks MCP servers + skills
3. ✍️ **CoderAgent** writes production-ready ADK Python code
4. 🧪 **CriticAgent** runs the generated agent in a sandbox, detects errors, and iterates
5. 🚢 **DeployAgent** packages it as a runnable folder + optional Cloud Run deployment

The user watches this happen in a live streaming UI, then downloads a working agent.

---

## ✅ Course Concepts Demonstrated

| Concept | Where It Lives |
|---|---|
| **Multi-agent systems (ADK)** | 5 specialist sub-agents orchestrated by a root `VibeStudioAgent` |
| **MCP servers** | Custom MCP server (`agent_registry`) + integration with filesystem MCP |
| **Agent skills** | `code_generation`, `sandbox_test`, `spec_validation` skills |
| **Security features** | Sandboxed code execution, prompt-injection guards, secret redaction, allow-listed MCP tools |
| **Spec-driven vibe coding** | The whole system IS a spec-driven code generator |

---

## 📦 Project Structure

```
vibestudio/
├── README.md                     ← you are here
├── docs/
│   ├── ARCHITECTURE.md           ← full system design
│   ├── DEMO_SCRIPT.md            ← 5-min video script
│   └── WRITEUP.md                ← 2500-word Kaggle writeup
├── specs/
│   ├── 00_project_spec.md        ← master spec for Cursor
│   ├── 01_planner_agent.md
│   ├── 02_architect_agent.md
│   ├── 03_coder_agent.md
│   ├── 04_critic_agent.md
│   ├── 05_deploy_agent.md
│   ├── 06_mcp_registry_server.md
│   ├── 07_frontend.md
│   └── 08_security.md
├── backend/                      ← FastAPI + ADK
│   ├── main.py
│   ├── agents/                   ← 5 sub-agents
│   ├── mcp_servers/              ← custom MCP servers
│   └── skills/                   ← reusable agent skills
├── frontend/                     ← Next.js live UI
├── examples/                     ← demo agent outputs
├── tests/
├── scripts/                      ← build + deploy scripts
└── .cursor/rules.md              ← Cursor coding rules
```

---

## 🏃 Quick Start (for Cursor / developers)

```bash
# 1. Read the master spec
cat specs/00_project_spec.md

# 2. Install
cd backend && pip install -r requirements.txt
cd ../frontend && npm install

# 3. Set env
cp backend/.env.example backend/.env
# Add GOOGLE_API_KEY

# 4. Run
cd backend && uvicorn main:app --reload &
cd frontend && npm run dev

# 5. Open http://localhost:3000
```

---

## 🎬 Demo Flow (used in video)

1. User types: *"Build me a Slack standup summarizer agent"*
2. UI streams: `[Planner] parsing intent...` → `[Architect] designing 3-agent system...` → `[Coder] writing agent.py (127 lines)...` → `[Critic] testing... ✅ passed 4/4 checks` → `[Deploy] packaged as slack-standup-agent.zip`
3. User clicks **Download** → gets a runnable ADK project
4. User clicks **Run in Cloud** → live agent responds

---

## 📜 License

Apache 2.0 — free to use, remix, and submit as your own capstone (just don't literally copy the writeup 😉).
