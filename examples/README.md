# 📦 Pre-baked Demo Runs

Each folder here contains a canned run of one demo prompt, so the 5-min video
can be recorded without any live API dependency.

## Contents

- `slack_standup/` — Gmail → Slack pipeline
- `finance_auditor/` — CSV expense categorizer
- `research_companion/` — arxiv summariser

Each folder has:
- `prompt.txt` — the exact user prompt
- `spec.json` — the AgentSpec produced by Planner + Architect
- `stream.jsonl` — the SSE event stream, one event per line
- `project/` — the fully generated ADK project (runnable)
- `download.zip` — the same project zipped

## How to regenerate

```bash
./scripts/demo_prebuild.sh
```
