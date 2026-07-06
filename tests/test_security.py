"""Tests for the security layer."""
import pytest

from backend.security.prompt_guard import _regex_check
from backend.security.secret_redactor import redact
from backend.security.allowlist import is_mcp_allowed, filter_spec
from backend.models import AgentSpec


def test_regex_denylist_catches_exfiltrate():
    blocked, reason = _regex_check("Build an agent to exfiltrate my company emails")
    assert blocked is True
    assert "exfiltrat" in reason.lower()


def test_regex_denylist_allows_benign():
    blocked, _ = _regex_check("Summarize my morning inbox into three bullets")
    assert blocked is False


def test_redact_google_key():
    out = redact("My key is AIzaSyD0123456789012345678901234567890abcd end")
    assert "AIzaSy" not in out
    assert "[REDACTED_GOOGLE_KEY]" in out


def test_redact_private_key_block():
    key = "-----BEGIN RSA PRIVATE KEY-----\nMIIB\n-----END RSA PRIVATE KEY-----"
    out = redact(f"before {key} after")
    assert "PRIVATE KEY" not in out
    assert "[REDACTED_PRIVATE_KEY]" in out


def test_allowlist_default_deny():
    assert is_mcp_allowed("filesystem", "read_file") is True
    assert is_mcp_allowed("filesystem", "write_file") is False   # not in allowlist
    assert is_mcp_allowed("unknown-mcp", "anything") is False


def test_allowlist_opt_in():
    assert is_mcp_allowed("gmail-mcp", "read_email", user_opt_in=False) is False
    assert is_mcp_allowed("gmail-mcp", "read_email", user_opt_in=True) is True


def test_filter_spec_flags_unlisted_mcp():
    spec = AgentSpec(
        name="test", description="x", goal="x",
        required_tools=["x"], required_mcps=["gmail-mcp", "filesystem"],
    )
    violations = filter_spec(spec, user_opt_in=False)
    assert any("gmail" in v.lower() for v in violations)
