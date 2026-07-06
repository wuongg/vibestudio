# 🏛️ Spec 02 — ArchitectAgent

**File:** `backend/agents/architect.py`
**Model:** `gemini-2.0-flash-exp`
**Job:** Take an `AgentSpec` from Planner and design the multi-agent topology.

---

## Input

An `AgentSpec` with empty `sub_agents`.

## Output

The same `AgentSpec` with `sub_agents` populated.

Example — Slack standup summarizer:

```json
{
  "sub_agents": [
    {
      "name": "EmailReaderAgent",
      "role": "Fetches emails from Gmail",
      "instruction": "Fetch emails from the last 24h in the user's inbox...",
      "tools": ["read_email", "search_email"]
    },
    {
      "name": "SummarizerAgent",
      "role": "Turns emails into a standup bullet list",
      "instruction": "Read the emails and produce 3-5 bullet points...",
      "tools": []
    },
    {
      "name": "SlackPosterAgent",
      "role": "Posts to Slack",
      "instruction": "Post the summary to the target channel...",
      "tools": ["post_slack_message"]
    }
  ]
}
```

---

## System instruction

```
You are the Architect sub-agent of VibeStudio.

Given an AgentSpec with `sub_agents=[]`, DESIGN a minimal, clean multi-agent topology.

Rules:
1. Prefer 2–4 sub-agents. Only use more if the task genuinely requires it.
2. Each sub-agent has ONE clear responsibility (single-responsibility principle).
3. Each sub-agent's `instruction` is a full system prompt (150-400 tokens), written in second person ("You are ...").
4. Only attach tools the sub-agent actually needs — no kitchen sinks.
5. Prefer ADK's built-in agent-to-agent messaging over shared state.
6. If a sub-agent needs an MCP tool, make sure that MCP is in `required_mcps`.
7. Add `security_notes` if the topology introduces new risks.

Output the SAME AgentSpec JSON, with sub_agents filled in. Do not remove other fields.
```

---

## Tools attached

```python
tools = [
    list_available_mcps,
    lookup_agent_pattern,   # queries the agent_registry MCP for past designs
]
```

```python
@tool
def lookup_agent_pattern(task_type: str) -> list[dict]:
    """Find past successful agent designs for a similar task type.
    Uses the agent_registry MCP server (semantic search over stored specs)."""
```

---

## Design heuristics (embedded in prompt as few-shot examples)

**Pattern A — Fetch → Process → Deliver:**
Used for pipelines like email→summary→slack, csv→analysis→report.
3 agents: `FetcherAgent`, `ProcessorAgent`, `DelivererAgent`.

**Pattern B — Router + Specialists:**
Used when input can go many ways. A `RouterAgent` classifies then dispatches.

**Pattern C — Loop with Critic:**
Used for creative/coding tasks: `GeneratorAgent` + `CriticAgent` in a loop (max 3 iters).

Include all 3 as few-shot examples in the prompt.

---

## Streaming events

```python
yield {"agent": "ArchitectAgent", "status": "working", "message": "Selecting design pattern: Fetch→Process→Deliver"}
yield {"agent": "ArchitectAgent", "status": "working", "message": "Designed 3 sub-agents"}
yield {"agent": "ArchitectAgent", "status": "done", "message": "Topology complete", "payload": updated_spec}
```

---

## Skeleton

```python
architect_agent = Agent(
    name="ArchitectAgent",
    model="gemini-2.0-flash-exp",
    instruction=SYSTEM_PROMPT,
    tools=[list_available_mcps, lookup_agent_pattern],
    output_schema=AgentSpec,
)
```
