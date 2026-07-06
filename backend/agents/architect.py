"""ArchitectAgent — designs the multi-agent topology for a given AgentSpec."""
from __future__ import annotations

import json
from google.adk import Agent
from .tool_compat import tool

from ..models import AgentSpec
from ..config import GEMINI_FLASH_MODEL
from .prompts import ARCHITECT_PROMPT
from .planner import list_available_mcps


@tool
def lookup_agent_pattern(task_type: str) -> str:
    """Return known-good multi-agent design patterns for a task type."""
    patterns = {
        "pipeline": {
            "name": "Fetch → Process → Deliver",
            "agents": ["FetcherAgent", "ProcessorAgent", "DelivererAgent"],
        },
        "router": {
            "name": "Router + Specialists",
            "agents": ["RouterAgent", "SpecialistA", "SpecialistB"],
        },
        "loop": {
            "name": "Generator + Critic loop",
            "agents": ["GeneratorAgent", "CriticAgent"],
        },
    }
    return json.dumps(patterns)


architect_agent = Agent(
    name="ArchitectAgent",
    model=GEMINI_FLASH_MODEL,
    instruction=ARCHITECT_PROMPT,
    tools=[list_available_mcps, lookup_agent_pattern],
)
