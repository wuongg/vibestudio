# 🎨 Cursor Rules for VibeStudio

You are helping build **VibeStudio** — a Kaggle capstone project. Read this file first, every time.

## 📚 Read order

1. `README.md` — the pitch
2. `specs/00_project_spec.md` — the MASTER SPEC (single source of truth)
3. Then the numbered spec files 01–08 in order

## 🎯 Golden rules

1. **Follow specs verbatim.** The specs in `specs/*.md` are the source of truth. If a spec says "use `gemini-2.0-flash-exp`", use exactly that. Don't substitute models, endpoints, or file paths.

2. **Build order matters.** Follow section 8 of `specs/00_project_spec.md`. Do not skip ahead — later modules depend on earlier ones.

3. **ADK imports (memorize these):**
   ```python
   from google.adk import Agent, Runner
   from google.adk.tools import tool
   from google.adk.tools.mcp_toolset import MCPToolset, StdioServerParameters
   ```

4. **Every agent has `name`, `model`, `instruction`, `tools` at minimum.** Multi-agent adds `sub_agents=[...]`.

5. **Prompts must be complete.** No `# TODO: fill in prompt`. Write the actual prompt inline (spec files contain them verbatim under "System instruction").

6. **Streaming is mandatory.** The backend uses SSE. Every long-running agent step must `yield` a status event (see `specs/*.md` "Streaming events" sections).

7. **Security first.** Every user-facing string passes through `secret_redactor.redact()` before streaming. Every prompt passes through `prompt_guard.is_malicious()` before reaching Planner.

8. **Type hints + Pydantic everywhere.** Use `AgentSpec`, `SubAgentSpec`, `GeneratedProject`, `TestReport` from `backend/models.py`.

9. **No placeholders in generated code.** When CoderAgent produces user-facing code, it must be runnable. Stub external APIs with realistic mock data if credentials aren't provided.

10. **Test what you build.** Every new module gets a corresponding test in `tests/`. Use `pytest`.

## 🏗️ File naming conventions

- Backend Python: `snake_case.py`
- Frontend TS/TSX: `PascalCase.tsx` for components, `camelCase.ts` for utils
- Specs: `NN_kebab_case.md`

## 🎨 UI rules

- Dark mode only
- Colors per agent (see `specs/07_frontend.md` design tokens)
- Every sub-agent event shows a spinner while `working`, ✅ when `done`, ❌ when `error`
- Use `lucide-react` icons only (no emoji in component code, emoji OK in copy)

## 🚫 Never

- Never hardcode secrets. Always `os.getenv("GOOGLE_API_KEY")`.
- Never write to the filesystem outside `./outputs/{session_id}/` or `./downloads/`.
- Never execute generated code outside `sandbox.run_in_sandbox()`.
- Never add features that aren't in the spec. If you think of one, add it to `docs/FUTURE.md` instead.

## ✅ Deliverable checklist (before you say "done")

- [ ] `./scripts/dev.sh` starts both backend + frontend
- [ ] Visiting `http://localhost:3000` shows the home page
- [ ] Clicking a demo prompt streams 5 sub-agents live
- [ ] Downloads a zip that runs with `python main.py`
- [ ] `pytest backend/tests` all green
- [ ] All specs are implemented (no `TODO`s left in code)

## 🕐 Time budget (1 day)

| Hours | Task |
|-------|------|
| 0-1 | Models + security + skills |
| 1-3 | 5 sub-agents (planner → deployer) |
| 3-4 | MCP registry server + root_agent wiring |
| 4-5 | FastAPI + SSE plumbing |
| 5-8 | Full frontend |
| 8-9 | Pre-bake 3 demo runs in `examples/` |
| 9-10 | Test all 3 demos end-to-end |
| 10-11 | Record 5-min video |
| 11-12 | Finalize writeup + push GitHub + submit |

Go build. 🚀
