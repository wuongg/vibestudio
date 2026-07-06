"""
Rule-based fallbacks for Planner + Architect.

Why they exist: reliable + fast + no API cost for the demo path. The ADK
planner_agent / architect_agent are still real and used when LLM mode is on.
"""
from __future__ import annotations

import re
from ..models import AgentSpec, SubAgentSpec


# ── keyword → tools/mcps ───────────────────────────────────
_KEYWORD_MAP = [
    (["gmail", "email", "inbox"], ["read_email", "search_email"], ["gmail-mcp"]),
    (["slack", "channel"], ["post_slack_message"], ["slack-mcp"]),
    (["calendar", "meeting", "schedule"], ["list_calendar_events", "create_event"], ["gcalendar-mcp"]),
    (["csv", "spreadsheet", "expenses", "budget"], ["read_csv", "write_csv"], ["filesystem"]),
    (["arxiv", "papers", "research", "web", "url"], ["fetch_url"], ["fetch"]),
    (["github", "repo", "pull request", "pr"], ["list_repos", "read_file", "open_pr"], ["github-mcp"]),
    (["notion", "wiki"], ["read_page", "create_page"], ["notion-mcp"]),
    (["sqlite", "database", "sql"], ["query"], ["sqlite-mcp"]),
]


def heuristic_plan(user_prompt: str) -> AgentSpec:
    p = (user_prompt or "").lower()
    tools: list[str] = []
    mcps: list[str] = []
    for kws, ts, ms in _KEYWORD_MAP:
        if any(k in p for k in kws):
            tools.extend(t for t in ts if t not in tools)
            mcps.extend(m for m in ms if m not in mcps)

    # name = first ~4 words, kebab-cased
    words = re.findall(r"[A-Za-z]+", user_prompt or "")
    name = "-".join((words[:4] or ["custom", "agent"])).lower()
    name = re.sub(r"^(build|make|create)-(me|a|an|the)?-?", "", name).strip("-") or "custom-agent"

    return AgentSpec(
        name=name,
        description=(user_prompt or "Custom agent")[:180],
        goal=user_prompt or "Solve a real-world task for the user.",
        user_inputs=[f"credentials for {m}" for m in mcps] or ["user request"],
        required_tools=tools or ["respond"],
        required_mcps=mcps,
        sub_agents=[],
        security_notes=[
            "Credentials must come from environment variables — never hardcode.",
            "Prompt-guard runs on every user input.",
        ],
    )


def heuristic_architect(spec: AgentSpec) -> AgentSpec:
    """
    Very simple: pick the Fetch→Process→Deliver pattern when there's an input
    source AND an output sink, else a single specialist.
    """
    ins = {"read_email", "search_email", "read_csv", "fetch_url", "list_repos",
           "read_page", "query", "list_calendar_events"}
    outs = {"post_slack_message", "send_email", "write_csv", "open_pr",
            "create_page", "create_event"}

    has_in = any(t in ins for t in spec.required_tools)
    has_out = any(t in outs for t in spec.required_tools)

    subs: list[SubAgentSpec] = []
    if has_in and has_out:
        subs = [
            SubAgentSpec(
                name="FetcherAgent",
                role="Fetches input data",
                instruction=(
                    "You are the Fetcher. Retrieve the source data required by the user's "
                    "request using your tools. Return the raw items as a JSON list. "
                    "Never process or filter — just fetch."
                ),
                tools=[t for t in spec.required_tools if t in ins],
            ),
            SubAgentSpec(
                name="ProcessorAgent",
                role="Transforms input into the desired output",
                instruction=(
                    "You are the Processor. Take the JSON list from FetcherAgent and "
                    "transform it into the exact format the DelivererAgent expects. "
                    "Be concise, factual, and follow the user's original goal."
                ),
                tools=[],
            ),
            SubAgentSpec(
                name="DelivererAgent",
                role="Sends the output to its destination",
                instruction=(
                    "You are the Deliverer. Send the ProcessorAgent's output to the "
                    "target destination using your tools. Confirm delivery."
                ),
                tools=[t for t in spec.required_tools if t in outs],
            ),
        ]
    else:
        subs = [
            SubAgentSpec(
                name="SpecialistAgent",
                role="Handles the whole task end-to-end",
                instruction=(
                    "You are a specialist agent. Fulfil the user's request using your tools. "
                    "Be helpful, concise, and honest about limitations."
                ),
                tools=list(spec.required_tools),
            )
        ]

    spec.sub_agents = subs
    return spec
