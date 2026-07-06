"""Tests for the deterministic planner + architect heuristics."""
from backend.agents.heuristics import heuristic_plan, heuristic_architect


def test_plan_detects_gmail_slack():
    spec = heuristic_plan("Summarize my Gmail into a daily Slack standup")
    assert "gmail-mcp" in spec.required_mcps
    assert "slack-mcp" in spec.required_mcps
    assert "read_email" in spec.required_tools
    assert "post_slack_message" in spec.required_tools


def test_plan_detects_csv():
    spec = heuristic_plan("Categorize my expenses from a CSV and flag anomalies")
    assert "filesystem" in spec.required_mcps


def test_architect_picks_pipeline_pattern():
    spec = heuristic_plan("Summarize my Gmail into a daily Slack standup")
    spec = heuristic_architect(spec)
    names = [sa.name for sa in spec.sub_agents]
    assert names == ["FetcherAgent", "ProcessorAgent", "DelivererAgent"]


def test_architect_single_specialist_when_no_pipeline():
    spec = heuristic_plan("Just help me brainstorm ideas")
    spec = heuristic_architect(spec)
    assert len(spec.sub_agents) == 1
    assert spec.sub_agents[0].name == "SpecialistAgent"
