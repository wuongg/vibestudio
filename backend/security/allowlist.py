"""
MCP allowlist — only vetted MCP servers + tools can be attached to a generated agent.
"""
from __future__ import annotations

# Structure: server_name -> set of allowed tool names
ALLOWED_MCP_SERVERS: dict[str, set[str]] = {
    "filesystem":  {"read_file", "list_dir"},          # deliberately NO write outside sandbox
    "fetch":       {"fetch_url"},
    "sqlite-mcp":  {"query"},                          # read-only
    "gcalendar-mcp": {"list_events"},                  # read-only
    # gmail-mcp / slack-mcp / github-mcp gated behind explicit user opt-in only
}

# Servers that require explicit user opt-in
OPT_IN_SERVERS: set[str] = {"gmail-mcp", "slack-mcp", "github-mcp"}


def is_mcp_allowed(server: str, tool: str, user_opt_in: bool = False) -> bool:
    """Return True if the server+tool combo is allowed."""
    if server in OPT_IN_SERVERS:
        return user_opt_in  # user must explicitly enable
    allowed_tools = ALLOWED_MCP_SERVERS.get(server)
    if allowed_tools is None:
        return False
    return tool in allowed_tools


def filter_spec(spec: "AgentSpec", user_opt_in: bool = False) -> list[str]:
    """Given an AgentSpec, return a list of MCP tool references that violate the allowlist."""
    violations: list[str] = []
    for mcp in spec.required_mcps:
        # bare server name — check if allowed at all
        if mcp not in ALLOWED_MCP_SERVERS and mcp not in OPT_IN_SERVERS:
            violations.append(f"MCP server not on allowlist: {mcp}")
        elif mcp in OPT_IN_SERVERS and not user_opt_in:
            violations.append(f"MCP server requires user opt-in: {mcp}")
    return violations
