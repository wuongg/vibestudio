"""
Skill: spec_validation — checks that an AgentSpec is complete + safe.
Used by PlannerAgent and RootAgent.
"""
from __future__ import annotations

from ..models import AgentSpec
from ..security.allowlist import filter_spec


def validate_spec(spec: AgentSpec, user_opt_in: bool = False) -> dict:
    """
    Return {"valid": bool, "issues": [str]}.
    """
    issues: list[str] = []

    # Required fields
    if not spec.name or " " in spec.name:
        issues.append("name must be a non-empty kebab-case string")
    if not spec.description:
        issues.append("description is required")
    if not spec.goal:
        issues.append("goal is required")
    if not spec.required_tools and not spec.required_mcps:
        issues.append("must specify at least one required_tool or required_mcp")

    # Allowlist
    issues.extend(filter_spec(spec, user_opt_in=user_opt_in))

    return {"valid": len(issues) == 0, "issues": issues}
