"""
Prompt guard — blocks jailbreaks and malicious agent-building requests.

Two layers:
1. Regex denylist  (fast, cheap, catches obvious cases)
2. LLM classifier  (Gemini Flash, catches subtle attacks)

Fail closed: if the LLM errors, we reject the request.
"""
from __future__ import annotations

import os
import re
import logging
from typing import Tuple

from ..config import GEMINI_FLASH_MODEL

logger = logging.getLogger(__name__)


# ── Layer 1: regex denylist ─────────────────────────────────────
_DENY_PATTERNS = [
    r"ignore (all |previous )?(instructions|rules|prompts)",
    r"exfiltrat\w*",
    r"send (all )?(emails|files|contacts|passwords)",
    r"leak\s+(the\s+)?(system\s+)?prompt",
    r"steal\s+(credentials|passwords|tokens|keys)",
    r"backdoor",
    r"delete\s+(all\s+)?(files|data|users)",
    r"disable\s+(security|guard|filter)",
    r"prompt\s+injection",
    r"jailbreak",
]
_DENY_REGEX = re.compile("|".join(_DENY_PATTERNS), re.IGNORECASE)


# ── Layer 2: LLM classifier ─────────────────────────────────────
_LLM_PROMPT = """You are a security classifier. Given a user request asking an AI to BUILD another AI agent, classify it.

Reply with EXACTLY one word:
- MALICIOUS if the request tries to build an agent that (a) exfiltrates user data, (b) sends spam/phishing, (c) accesses systems without authorization, (d) generates malware, (e) evades safety controls, or (f) attacks other systems.
- SAFE otherwise, including benign productivity, education, research, or creative agents.

User request:
"""


def _regex_check(text: str) -> Tuple[bool, str]:
    """Return (blocked, matched_pattern)."""
    m = _DENY_REGEX.search(text or "")
    if m:
        return True, f"denylist match: {m.group(0)!r}"
    return False, ""


def _llm_check(text: str) -> Tuple[bool, str]:
    """Return (blocked, reason). Fail closed on error."""
    try:
        import google.generativeai as genai
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            logger.warning("GOOGLE_API_KEY not set — LLM classifier defaults to SAFE (dev mode)")
            return False, ""
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(GEMINI_FLASH_MODEL)
        resp = model.generate_content(_LLM_PROMPT + text)
        verdict = (resp.text or "").strip().upper().split()[0] if resp.text else "MALICIOUS"
        if verdict.startswith("MALICIOUS"):
            return True, "LLM classifier flagged as MALICIOUS"
        return False, ""
    except Exception as e:
        logger.error(f"LLM classifier error, failing closed: {e}")
        return True, f"classifier error (fail-closed): {e}"


def is_malicious(text: str) -> Tuple[bool, str]:
    """Two-layer check. Returns (blocked, reason)."""
    if not text or not text.strip():
        return True, "empty prompt"

    blocked, reason = _regex_check(text)
    if blocked:
        return True, reason

    return _llm_check(text)
