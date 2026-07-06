"""CoderAgent — turns an AgentSpec into a runnable ADK project.

Uses the deterministic `generate_adk_code` skill as a scaffold, then can
optionally enrich with the LLM (Gemini 2.5 Pro).
"""
from __future__ import annotations

import json
from google.adk import Agent
from .tool_compat import tool

from ..models import AgentSpec, GeneratedProject
from ..skills.code_generation import generate_adk_code
from ..config import GEMINI_PRO_MODEL
from .prompts import CODER_PROMPT


@tool
def scaffold_project(spec_json: str) -> str:
    """Deterministically scaffold the whole ADK project from an AgentSpec.
    Returns a JSON GeneratedProject."""
    spec = AgentSpec.parse_raw(spec_json)
    project = generate_adk_code(spec)
    return project.json()


coder_agent = Agent(
    name="CoderAgent",
    model=GEMINI_PRO_MODEL,  # highest code quality
    instruction=CODER_PROMPT,
    tools=[scaffold_project],
)


def generate_project(spec: AgentSpec) -> GeneratedProject:
    """Deterministic fallback used by the orchestrator; safe under load."""
    return generate_adk_code(spec)
