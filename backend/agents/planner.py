"""
PlannerAgent — turns a free-form user prompt into a structured AgentSpec.

See specs/01_planner_agent.md for full details.
"""
from __future__ import annotations

import json
import logging
from typing import Optional

from google.adk import Agent
from .tool_compat import tool

from ..models import AgentSpec, SubAgentSpec
from ..skills.spec_validation import validate_spec as _validate
from ..security.prompt_guard import is_malicious
from ..config import GEMINI_FLASH_MODEL
from .prompts import PLANNER_PROMPT

logger = logging.getLogger(__name__)

# ── Tools ─────────────────────────────────────────────────────
@tool
def list_available_mcps() -> str:
    """Return the seed catalogue of known MCP servers (JSON string)."""
    from pathlib import Path
    p = Path(__file__).parent.parent / "data" / "mcp_registry.json"
    return p.read_text(encoding="utf-8") if p.exists() else "[]"


@tool
def validate_agent_spec(spec_json: str) -> str:
    """Validate an AgentSpec JSON. Returns JSON: {valid: bool, issues: [str]}."""
    try:
        spec = AgentSpec.parse_raw(spec_json)
        return json.dumps(_validate(spec))
    except Exception as e:
        return json.dumps({"valid": False, "issues": [f"parse error: {e}"]})


@tool
def refuse(reason: str) -> str:
    """Politely refuse and halt the pipeline."""
    return json.dumps({"refused": True, "reason": reason})


# ── Agent ─────────────────────────────────────────────────────
planner_agent = Agent(
    name="PlannerAgent",
    model=GEMINI_FLASH_MODEL,
    instruction=PLANNER_PROMPT,
    tools=[list_available_mcps, validate_agent_spec, refuse],
)


# ── Helpers for the orchestrator ──────────────────────────────
def preflight(user_prompt: str) -> tuple[bool, str]:
    """Run prompt-guard BEFORE hitting the LLM. Returns (safe, reason_if_blocked)."""
    blocked, reason = is_malicious(user_prompt)
    return (not blocked), reason


def parse_spec_from_llm_output(text: str) -> Optional[AgentSpec]:
    """Extract JSON from LLM output; tolerate ```json fences."""
    txt = (text or "").strip()
    if txt.startswith("```"):
        # strip fences
        txt = txt.strip("`")
        if txt.lower().startswith("json"):
            txt = txt[4:]
        txt = txt.strip("`").strip()
    try:
        return AgentSpec.parse_raw(txt)
    except Exception as e:
        logger.warning(f"Could not parse spec from LLM output: {e}")
        return None
