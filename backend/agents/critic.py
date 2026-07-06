"""CriticAgent — sandbox-tests the generated project and returns a TestReport."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from google.adk import Agent
from .tool_compat import tool

from ..models import GeneratedProject, TestReport
from ..skills.sandbox_test import run_all_checks
from ..config import GEMINI_FLASH_MODEL
from .prompts import CRITIC_PROMPT


@tool
def run_project_checks(project_json: str) -> str:
    """Run all 4 checks (syntax/imports/startup/smoke_test) on a GeneratedProject.
    Returns a TestReport JSON."""
    project = GeneratedProject.parse_raw(project_json)
    with tempfile.TemporaryDirectory() as td:
        report = run_all_checks(project, Path(td))
    return report.json()


critic_agent = Agent(
    name="CriticAgent",
    model=GEMINI_FLASH_MODEL,
    instruction=CRITIC_PROMPT,
    tools=[run_project_checks],
)


def validate_project(project: GeneratedProject, workdir: Path) -> TestReport:
    """Deterministic path used by orchestrator."""
    return run_all_checks(project, workdir)
