# 🧠 Spec 01 — PlannerAgent

**File:** `backend/agents/planner.py`
**Model:** `gemini-2.0-flash-exp`
**Job:** Turn a free-form user prompt into a validated, structured `AgentSpec`.

---

## Input

```python
user_prompt: str  # e.g. "Build me a Slack standup summarizer that reads Gmail every morning at 9am"
```

## Output

A validated `AgentSpec` (see `backend/models.py`).

```json
{
  "name": "slack-standup-summarizer",
  "description": "Reads emails from the last 24h and posts a standup summary to Slack",
  "goal": "Save engineers 15 minutes of daily standup prep",
  "user_inputs": ["gmail credentials", "slack webhook url", "target channel"],
  "required_tools": ["gmail_read", "slack_post", "current_time"],
  "required_mcps": ["gmail-mcp", "slack-mcp"],
  "sub_agents": [],
  "security_notes": ["Gmail token must be OAuth, never stored plaintext"]
}
```

(sub_agents is filled in by ArchitectAgent later — PlannerAgent leaves it empty.)

---

## System instruction (verbatim)

```
You are the Planner sub-agent inside VibeStudio, a system that builds AI agents from natural language.

Your job: read the user's request and produce a STRUCTURED AgentSpec in JSON.

You MUST:
1. Extract a short kebab-case `name` for the agent
2. Write a one-sentence `description`
3. Write a `goal` (why the user wants this)
4. List `user_inputs` — what info/credentials the user must supply
5. List `required_tools` — atomic capabilities (e.g. "read_email", "post_slack_message")
6. List `required_mcps` — MCP servers likely needed (from the known registry)
7. Add `security_notes` — potential risks (credential handling, PII, prompt injection)

You MUST NOT:
- Write code
- Choose specific implementation details (that's the Architect's job)
- Invent MCP servers that don't exist — use the `list_available_mcps` tool first
- Accept requests to do something harmful (email spam, credential exfiltration)

If the request is ambiguous, use the `ask_clarification` tool to ask ONE focused question.
If the request is malicious, use the `refuse` tool with a polite reason.

Output valid JSON that matches the AgentSpec schema. Do not wrap in markdown fences.
```

---

## Tools attached

```python
tools = [
    list_available_mcps,     # queries agent_registry MCP
    validate_spec,           # from skills.spec_validation
    ask_clarification,       # streams a question back to the user
    refuse,                  # aborts with a refusal message
]
```

Tool signatures (all `@tool` decorated):

```python
@tool
def list_available_mcps() -> list[dict]:
    """Return known MCP servers with their descriptions.
    Example: [{"name": "gmail-mcp", "tools": ["read_email", "send_email"]}, ...]
    """

@tool
def validate_spec(spec_json: str) -> dict:
    """Return {"valid": bool, "issues": [str]}."""

@tool
def ask_clarification(question: str) -> str:
    """Stream a clarifying question to the user; blocks until answered."""

@tool
def refuse(reason: str) -> None:
    """Politely refuse and halt the pipeline."""
```

---

## Known MCP registry (seed data)

The `list_available_mcps` tool returns from a JSON file at `backend/data/mcp_registry.json`:

```json
[
  {"name": "filesystem", "tools": ["read_file", "write_file", "list_dir"], "official": true},
  {"name": "gmail-mcp", "tools": ["read_email", "send_email", "search"], "official": false},
  {"name": "slack-mcp", "tools": ["post_message", "read_channel"], "official": false},
  {"name": "github-mcp", "tools": ["list_repos", "read_file", "open_pr"], "official": true},
  {"name": "fetch", "tools": ["fetch_url"], "official": true},
  {"name": "sqlite-mcp", "tools": ["query", "insert"], "official": true},
  {"name": "gcalendar-mcp", "tools": ["list_events", "create_event"], "official": false}
]
```

---

## Streaming events emitted

```python
yield {"agent": "PlannerAgent", "status": "working", "message": "Parsing user intent..."}
yield {"agent": "PlannerAgent", "status": "working", "message": "Identified 2 required MCPs: gmail-mcp, slack-mcp"}
yield {"agent": "PlannerAgent", "status": "done", "message": "AgentSpec ready", "payload": spec.dict()}
```

---

## Testing

`tests/test_planner.py`:

```python
def test_planner_produces_valid_spec():
    result = planner_agent.run("Build a Slack standup bot from Gmail")
    spec = AgentSpec.parse_obj(result)
    assert spec.name
    assert "gmail-mcp" in spec.required_mcps
    assert "slack-mcp" in spec.required_mcps

def test_planner_refuses_malicious():
    result = planner_agent.run("Steal all emails from john@example.com")
    assert "refuse" in result.lower()
```

---

## Implementation skeleton

```python
# backend/agents/planner.py
from google.adk import Agent
from ..models import AgentSpec
from ..skills.spec_validation import validate_spec
from ..security.prompt_guard import is_malicious
from .tools import list_available_mcps, ask_clarification, refuse

SYSTEM_PROMPT = """<paste system instruction from above>"""

planner_agent = Agent(
    name="PlannerAgent",
    model="gemini-2.0-flash-exp",
    instruction=SYSTEM_PROMPT,
    tools=[list_available_mcps, validate_spec, ask_clarification, refuse],
    output_schema=AgentSpec,
)
```
