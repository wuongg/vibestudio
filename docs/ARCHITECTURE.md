# 🏛️ VibeStudio Architecture

## The big picture

VibeStudio is a **meta-agent** — an agent whose job is to build other agents.
The system itself is a multi-agent ADK application, and its output is another
multi-agent ADK application.

```
User request  ──▶  VibeStudio (5 sub-agents)  ──▶  Generated agent (2-4 sub-agents)
```

## Component diagram

```
                           ┌────────────────────┐
                           │   Next.js FE       │
                           │   3-panel Studio   │
                           └─────────┬──────────┘
                                     │ SSE
                           ┌─────────▼──────────┐
                           │   FastAPI backend  │
                           │   /api/build       │
                           │   /api/stream/{id} │
                           │   /api/download    │
                           └─────────┬──────────┘
                                     │
              ┌──────────────────────┴──────────────────────┐
              │              VibeStudioAgent (ADK)          │
              │              root_agent.py                  │
              └───┬──────┬──────┬──────┬──────┬─────────────┘
                  │      │      │      │      │
              ┌───▼─┐ ┌──▼──┐ ┌─▼──┐ ┌─▼──┐ ┌─▼───┐
              │Plan │ │Arch │ │Code│ │Crit│ │Deploy│
              └─────┘ └─────┘ └────┘ └────┘ └─────┘
                                     │
                    ┌────────────────┴────────────────┐
                    │      Security layer             │
                    │  • prompt_guard  • sandbox      │
                    │  • allowlist     • redactor     │
                    └────────────────┬────────────────┘
                                     │
                    ┌────────────────▼────────────────┐
                    │  MCP servers                    │
                    │  • agent_registry (custom, this repo)  │
                    │  • filesystem   (official)      │
                    └─────────────────────────────────┘
```

## Data flow (happy path)

1. User submits a prompt via `POST /api/build`.
2. `preflight()` runs `prompt_guard.is_malicious()` — blocks on regex or LLM verdict.
3. `PlannerAgent` (or heuristic fallback) → `AgentSpec`.
4. `ArchitectAgent` → fills in `sub_agents[]`.
5. `CoderAgent` calls `generate_adk_code(spec)` → `GeneratedProject`.
6. `CriticAgent` writes the project to a tempdir and runs 4 sandbox checks.
7. If any fail → suggestions fed back to CoderAgent, retry (max 3).
8. `DeployAgent` zips the project, saves via the custom `agent_registry` MCP.
9. `/api/download/{id}.zip` serves the file.

Every step yields an `AgentStreamEvent` to the SSE stream — the frontend renders a live progress panel.

## Why "meta"

VibeStudio's sub-agents (`PlannerAgent`, `ArchitectAgent`, ...) are ADK Agents.
The **product** of VibeStudio is ALSO an ADK Agent (with 2-4 sub-agents).
So the same framework builds AND is used by the built artefact — perfectly "vibe coding".

## Security threat model

| Threat | Mitigation |
|---|---|
| Malicious user prompt (jailbreak / build-malware) | `prompt_guard.py` — regex + LLM classifier, fail closed |
| Generated code contains network exfil | `sandbox.py` — subprocess with resource limits and scrubbed env |
| Generated agent uses unvetted MCP | `allowlist.py` — only whitelisted servers/tools allowed |
| Leaked API keys in logs / UI | `secret_redactor.py` on every SSE event |
| Runaway CPU / RAM in generated code | RLIMIT_CPU=30s, RLIMIT_AS=512MB in sandbox |

Assumption: operator (VibeStudio host) is trusted; adversary is the user. Full production isolation (Docker/gVisor) is the natural next step.

## Extensibility

Adding a new sub-agent = adding a file under `backend/agents/` + registering it as a sub_agent of `root_agent`. All streaming is handled uniformly through `AgentStreamEvent`.

Adding a new MCP = one entry in `backend/data/mcp_registry.json` + an allowlist decision in `backend/security/allowlist.py`.
