"""
Pydantic models — the type system shared across all VibeStudio agents.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field
import uuid

from .config import GEMINI_FLASH_MODEL


class SubAgentSpec(BaseModel):
    """A single sub-agent inside a generated multi-agent system."""
    name: str = Field(..., description="PascalCase agent name, e.g. EmailReaderAgent")
    role: str = Field(..., description="One-line description of what this agent does")
    instruction: str = Field(..., description="Full system prompt (150-400 tokens)")
    tools: list[str] = Field(default_factory=list, description="Tool names attached to this agent")
    model: str = Field(default=GEMINI_FLASH_MODEL)


class AgentSpec(BaseModel):
    """The blueprint of an agent to be built. Produced by Planner, refined by Architect."""
    name: str = Field(..., description="kebab-case name")
    description: str
    goal: str
    user_inputs: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)
    required_mcps: list[str] = Field(default_factory=list)
    sub_agents: list[SubAgentSpec] = Field(default_factory=list)
    security_notes: list[str] = Field(default_factory=list)
    retry_context: Optional[list[str]] = Field(default=None, description="If CriticAgent failed, its suggestions feed back here")


class GeneratedProject(BaseModel):
    """Output of CoderAgent — a complete runnable project."""
    files: dict[str, str] = Field(..., description="Map filename → file contents")
    entrypoint: str = "main.py"
    requirements: list[str] = Field(default_factory=list)


class Check(BaseModel):
    name: Literal["syntax", "imports", "startup", "smoke_test"]
    passed: bool
    detail: str = ""
    stderr: str = ""


class TestReport(BaseModel):
    """Output of CriticAgent."""
    passed: bool
    checks: list[Check] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class DeployResult(BaseModel):
    download_url: str
    cloud_run_url: Optional[str] = None
    summary: str


class AgentStreamEvent(BaseModel):
    """A single event streamed to the frontend via SSE."""
    agent: Literal["PlannerAgent", "ArchitectAgent", "CoderAgent", "CriticAgent", "DeployAgent", "RootAgent"]
    status: Literal["working", "done", "error", "idle"]
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    payload: Optional[dict] = None


class BuildSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_prompt: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    events: list[AgentStreamEvent] = Field(default_factory=list)
    final_spec: Optional[AgentSpec] = None
    final_project: Optional[GeneratedProject] = None
    final_report: Optional[TestReport] = None
    deploy_result: Optional[DeployResult] = None
