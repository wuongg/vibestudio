"""
Secret redactor — scrubs API keys, tokens, and private keys from any string
before it reaches logs or the browser.
"""
from __future__ import annotations

import re

_PATTERNS = [
    # Google API keys
    (re.compile(r"AIza[0-9A-Za-z\-_]{35}"), "[REDACTED_GOOGLE_KEY]"),
    # OpenAI-style keys
    (re.compile(r"sk-[A-Za-z0-9]{32,}"), "[REDACTED_OPENAI_KEY]"),
    # Slack tokens
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "[REDACTED_SLACK_TOKEN]"),
    # GitHub PATs
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "[REDACTED_GITHUB_PAT]"),
    # GitHub fine-grained
    (re.compile(r"github_pat_[A-Za-z0-9_]{80,}"), "[REDACTED_GITHUB_PAT]"),
    # Private keys (PEM blocks)
    (re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----[\s\S]+?-----END [A-Z ]+PRIVATE KEY-----"),
     "[REDACTED_PRIVATE_KEY]"),
    # AWS access keys
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED_AWS_KEY]"),
    # Generic bearer-like — key/token/secret variable followed by long value
    (re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*['\"]?([A-Za-z0-9+/=_\-]{20,})['\"]?"),
     r"\1=[REDACTED]"),
]


def redact(text: str | None) -> str:
    """Return `text` with all detected secrets replaced by [REDACTED_*] tags."""
    if not text:
        return text or ""
    out = text
    for pattern, replacement in _PATTERNS:
        out = pattern.sub(replacement, out)
    return out
