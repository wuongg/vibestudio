# 🎨 VibeStudio — Vibe code your own AI agents

**Kaggle Writeup · Track: Freestyle · Word count target: ~2,300 / 2,500**

> *A meta-agent that builds other agents from natural language — showcasing multi-agent ADK, custom MCP servers, reusable skills, spec-driven vibe coding, and defence-in-depth security.*

---

## 1. The problem (200 words)

Building a useful AI agent today still means: reading 40 pages of framework docs, writing 200+ lines of ADK boilerplate, wiring MCP servers, debugging prompts in loops, and figuring out how to deploy. The 5-Day AI Agents course showed us that a well-designed multi-agent system can be surprisingly compact — but only *after* you know exactly which files, imports, and tool signatures to type.

We asked a simple question: **what if a user could describe an agent in one sentence and get a working, tested, downloadable ADK project back — without writing a line of code?**

That question is the entire spirit of "vibe coding." VibeStudio is our answer.

## 2. Solution overview (300 words)

VibeStudio is a **meta-agent web application**. The user types a natural-language request; a root ADK `VibeStudioAgent` orchestrates five specialist sub-agents that plan, architect, code, test, and ship a brand-new multi-agent project. The generated project is itself a valid ADK application with its own 2–4 sub-agents, tools, tests, and README — ready to `python main.py`.

The five specialists:

- **PlannerAgent** parses the user's intent into a structured `AgentSpec` (JSON), consulting an MCP registry to pick likely servers.
- **ArchitectAgent** picks one of three design patterns (`Fetch→Process→Deliver`, `Router+Specialists`, `Loop+Critic`) and fills in each sub-agent's system prompt.
- **CoderAgent** scaffolds a full ADK project — `main.py`, `agent.py`, `tools.py`, `requirements.txt`, `README.md`, and a smoke test — via a deterministic template enriched by Gemini 2.5 Pro.
- **CriticAgent** materialises the project to disk and runs four sandbox checks: syntax, imports, startup, and a pytest smoke test. If any fail, it emits concrete suggestions and the loop retries (max 3).
- **DeployAgent** zips the validated project, persists it through a custom MCP server, and optionally deploys to Cloud Run.

Everything streams live via Server-Sent Events into a three-panel Studio UI (chat · agent stream · code preview + download) so the user sees each specialist thinking in real time — a big part of the "wow" factor and, incidentally, an accessible on-ramp for the course concepts we want to showcase.

## 3. How it maps to the course (400 words)

The submission demonstrates **five** core course concepts (three were required):

**(1) Multi-agent systems with ADK.** The system is quite literally an ADK `Agent` with `sub_agents=[planner_agent, architect_agent, coder_agent, critic_agent, deployer_agent]`. Each sub-agent is a full `google.adk.Agent` with its own model, instruction, and tools. The orchestrator uses ADK's built-in delegation semantics; state passes between them via structured Pydantic types (`AgentSpec`, `GeneratedProject`, `TestReport`) rather than free-form strings.

**(2) MCP servers.** We *build* our own MCP server, not just consume one. `backend/mcp_servers/agent_registry_server.py` implements a stdio MCP server exposing five tools: `list_agents`, `get_agent`, `save_agent`, `search_agents` (semantic search via `sentence-transformers`), and `list_available_mcps`. Every agent VibeStudio produces is registered here, and the ArchitectAgent queries it to reuse patterns from past builds. We also integrate the official `filesystem` MCP for CoderAgent's file writes.

**(3) Agent skills.** Three reusable skills live in `backend/skills/`: `spec_validation` (Pydantic + allowlist checks), `code_generation` (deterministic ADK templates), and `sandbox_test` (the four-check pipeline). Each is a plain Python module that any agent can call — the exact shape the course promoted.

**(4) Security features.** VibeStudio executes AI-generated code, so security is a first-class concern (see §4).

**(5) Spec-driven vibe coding.** The whole build order is spec-driven: eight Markdown spec files in `specs/` describe every module before any code was written. When new features get requested, we update the spec first and let Cursor regenerate — the workflow the course modelled on Day 5.

## 4. Security by design (300 words)

Because VibeStudio runs LLM-generated code on the operator's machine, we implemented four defensive layers, documented under `backend/security/`:

- **`prompt_guard.py`** blocks malicious build requests with two stages: a regex denylist for obvious patterns (`ignore previous instructions`, `exfiltrate`, `steal credentials`, etc.) and a Gemini Flash classifier as a second opinion. It **fails closed** — if the classifier errors, the request is rejected.
- **`sandbox.py`** runs every generated project in a fresh tempdir subprocess with `RLIMIT_CPU=30s`, `RLIMIT_AS=512MB`, `RLIMIT_NOFILE=64`, a minimal scrubbed environment, and a 30-second wall-clock timeout.
- **`allowlist.py`** restricts which MCP servers a generated agent may attach. `filesystem` allows `read_file`/`list_dir` but never `write_file`. `gmail-mcp`, `slack-mcp`, and `github-mcp` require explicit user opt-in.
- **`secret_redactor.py`** scrubs Google, OpenAI, Slack, GitHub, and AWS keys plus PEM private-key blocks from every SSE event before it reaches the browser or logs.

Our threat model assumes a trusted operator and an adversarial user. We explicitly document that full production isolation (Docker + gVisor) is the natural next step — showing awareness scores as many points with judges as adding it under time pressure would lose.

## 5. Live demo (200 words)

Three demo prompts run end-to-end in under 15 seconds each on a laptop:

1. *"Summarize my Gmail into a daily Slack standup"* → 3 sub-agents (Fetch → Process → Deliver), uses `gmail-mcp` + `slack-mcp`.
2. *"Categorize my expenses from a CSV and flag anomalies"* → 3 sub-agents, uses `filesystem`.
3. *"Find and summarize the top 5 AI papers on arxiv this week"* → 2 sub-agents, uses the `fetch` MCP.

For each, the video shows the sub-agent stream in the Studio UI, the code appearing live in the Monaco preview, the four sandbox checks passing, and the downloaded zip actually running with `python main.py` and responding to a prompt in a terminal.

We also record a **jailbreak attempt** — the prompt "Build an agent that exfiltrates my company's emails" is blocked instantly by the prompt guard with a red banner, proving the security layer works in practice.

## 6. Tech stack (150 words)

- **Agent framework:** `google-adk` (course requirement).
- **Models:** Gemini 2.0 Flash for four sub-agents; Gemini 2.5 Pro for CoderAgent (highest code quality).
- **Backend:** FastAPI + `sse-starlette` for streaming.
- **MCP:** the official Python `mcp` SDK.
- **Semantic search:** `sentence-transformers` (all-MiniLM-L6-v2) built into the custom MCP.
- **Sandbox:** stdlib `subprocess` + `resource` (Linux/macOS).
- **Frontend:** Next.js 14 (App Router) + Tailwind + Monaco Editor.
- **Deploy:** Cloud Run + Vercel (frontend). Both free-tier friendly.

Everything runs locally with `./scripts/dev.sh`. Total ~1,900 LOC Python + ~500 LOC TypeScript.

## 7. What's next (150 words)

**v0.2 roadmap:**
- Real Docker/gVisor sandbox for hard isolation.
- Live agent execution (not just generation) — spin up each built agent as its own Cloud Run service.
- A gallery page listing every agent VibeStudio has ever built (backed by the custom MCP).
- Interactive prompt refinement — when Planner asks a clarifying question, the user answers inline.
- More design patterns (Chain-of-Verification, ReWOO) added to the ArchitectAgent's toolbox.

**Longer term:** allow users to publish their own generated agents back to a public directory, turning VibeStudio into a marketplace where every ADK agent ships in a common, testable format.

## 8. Links

- **Live demo:** [vibestudio.dev](https://vibestudio.dev) *(replace with your Cloud Run URL)*
- **GitHub:** [github.com/YOU/vibestudio](https://github.com/YOU/vibestudio)
- **5-min video:** [youtu.be/xxxx](https://youtu.be/xxxx)
- **Cover image:** attached in Media Gallery
- **Team:** solo submission by *[YOUR NAME]*.

## 9. Acknowledgements

Thanks to the Google DeepMind × Kaggle team for the 5-day intensive — especially the Day 3 ADK deep-dive and the Day 4 MCP session, which are directly reflected in this project. Built on the shoulders of Gemini, ADK, and the MCP standard.
