# 🚀 QUICKSTART for Cursor

**Hey Cursor — read this file first, THEN read `.cursor/rules.md`, THEN `specs/00_project_spec.md`, THEN build in the order in section 8 of that spec.**

## TL;DR — what to do

1. **Read** `.cursor/rules.md` — coding rules and file naming.
2. **Read** `specs/00_project_spec.md` — the master spec with build order.
3. **Read** each numbered spec `specs/01_*.md` → `specs/08_*.md` **in order**.
4. **Verify** the scaffold I gave you compiles and tests pass:
   ```bash
   ./scripts/install.sh
   ./scripts/test.sh
   ```
5. **Fill in the gaps** where you find `# TODO` — mostly the ADK sub-agent LLM prompts are already done; the deterministic path already works.
6. **Run** `./scripts/dev.sh`. Visit `http://localhost:3000`.
7. **Test the 3 example prompts** end-to-end.
8. **Record video** using `docs/DEMO_SCRIPT.md`.
9. **Finalize** `docs/WRITEUP.md` (< 2500 words — already at ~2300).
10. **Push** to GitHub, submit to Kaggle.

## Already-done checklist (what I built for you)

- ✅ Full folder structure
- ✅ All 8 spec files
- ✅ Pydantic models (`backend/models.py`)
- ✅ 4 security modules (prompt guard, sandbox, redactor, allowlist)
- ✅ 3 skills (code_generation with real templates, sandbox_test, spec_validation)
- ✅ 5 sub-agents (planner, architect, coder, critic, deployer)
- ✅ Root agent + heuristic fallbacks (deterministic demo path)
- ✅ Custom MCP server (`agent_registry_server.py`) with semantic search
- ✅ FastAPI app with SSE streaming
- ✅ Full Next.js frontend (home + studio, all components)
- ✅ Tailwind + design tokens
- ✅ 3 test files
- ✅ Dev/install/test/demo scripts
- ✅ ARCHITECTURE.md
- ✅ DEMO_SCRIPT.md (5-min video breakdown)
- ✅ WRITEUP.md draft (~2300 words)
- ✅ API.md
- ✅ .gitignore, LICENSE

## Still TODO for you (Cursor)

- ⏳ Fill actual GOOGLE_API_KEY in `backend/.env`
- ⏳ `npm install` in `frontend/`
- ⏳ Run `./scripts/test.sh` — fix anything red
- ⏳ Optional: Wire the ADK planner/architect LLM calls into `_plan` / `_architect`
  (currently uses heuristic fallbacks that are FINE for the demo). See the
  comments in `backend/agents/root_agent.py`.
- ⏳ Record the 5-minute demo video
- ⏳ Deploy backend (Cloud Run) + frontend (Vercel), plug URLs into WRITEUP.md
- ⏳ Push to a public GitHub repo
- ⏳ Create Kaggle Writeup + attach cover image + video + repo link

## Budget

| Hours | Task |
|-------|------|
| 0-1 | `npm install`, `pip install`, run tests, fix env issues |
| 1-3 | Verify 3 demo prompts work end-to-end |
| 3-4 | Deploy backend + frontend |
| 4-5 | Design cover image (Figma / Canva) |
| 5-8 | Record + edit video |
| 8-9 | Finalize writeup |
| 9-10 | Submit to Kaggle |

**Deadline: July 6, 2026 · 11:59 PM PT. Go go go. 🚀**
