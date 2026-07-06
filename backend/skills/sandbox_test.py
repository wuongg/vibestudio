"""
Skill: sandbox_test — runs the 4 CriticAgent checks inside the security sandbox.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from ..models import GeneratedProject, TestReport, Check
from ..security.sandbox import run_in_sandbox


def _python_cmd(*args: str) -> list[str]:
    return [sys.executable, *args]


def _check_env() -> dict[str, str]:
    """Propagate credentials the generated agent expects at import time."""
    env: dict[str, str] = {}
    for key in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
        val = os.environ.get(key)
        if val:
            env[key] = val
    return env


def _write_project_to_disk(project: GeneratedProject, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    for fname, contents in project.files.items():
        p = dest / fname
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(contents, encoding="utf-8")
    return dest


def _syntax_check(project_dir: Path) -> Check:
    py_files = [str(p.relative_to(project_dir)) for p in project_dir.rglob("*.py")]
    if not py_files:
        return Check(name="syntax", passed=False, detail="no .py files found")
    result = run_in_sandbox(project_dir, _python_cmd("-m", "py_compile", *py_files), timeout=15)
    return Check(
        name="syntax",
        passed=result.exit_code == 0,
        detail=f"compiled {len(py_files)} files" if result.exit_code == 0 else "syntax error",
        stderr=result.stderr[:2000],
    )


def _import_check(project_dir: Path) -> Check:
    result = run_in_sandbox(
        project_dir,
        _python_cmd("-c", "import agent; print('OK')"),
        timeout=20,
        extra_env=_check_env(),
    )
    passed = result.exit_code == 0 and "OK" in result.stdout
    detail = (
        "agent module imports cleanly"
        if passed
        else f"import failed: {(result.stderr or result.stdout).strip()[:500]}"
    )
    return Check(
        name="imports",
        passed=passed,
        detail=detail,
        stderr=result.stderr[:2000],
    )


def _startup_check(project_dir: Path) -> Check:
    result = run_in_sandbox(
        project_dir,
        _python_cmd("-c", "from agent import root_agent; print('OK', root_agent.name)"),
        timeout=25,
        extra_env=_check_env(),
    )
    return Check(
        name="startup",
        passed=result.exit_code == 0 and "OK" in result.stdout,
        detail=result.stdout.strip()[:200],
        stderr=result.stderr[:2000],
    )


def _smoke_test(project_dir: Path, test_prompt: str = "hello") -> Check:
    # Minimal: run the smoke test file if present, else just re-import
    test_file = project_dir / "tests" / "test_agent.py"
    if test_file.exists():
        result = run_in_sandbox(
            project_dir,
            _python_cmd("-m", "pytest", "tests/", "-x", "-q"),
            timeout=25,
            extra_env=_check_env(),
        )
        return Check(
            name="smoke_test",
            passed=result.exit_code == 0,
            detail=result.stdout.strip()[:500],
            stderr=result.stderr[:2000],
        )
    return Check(name="smoke_test", passed=True, detail="no tests to run (skipped)")


def run_all_checks(project: GeneratedProject, workdir: Path) -> TestReport:
    """Run all 4 checks + assemble a TestReport."""
    project_dir = _write_project_to_disk(project, workdir)

    checks: list[Check] = []
    checks.append(_syntax_check(project_dir))
    # Only run downstream checks if syntax passes
    if checks[-1].passed:
        checks.append(_import_check(project_dir))
        if checks[-1].passed:
            checks.append(_startup_check(project_dir))
            checks.append(_smoke_test(project_dir))

    all_passed = all(c.passed for c in checks)
    errors = [c.stderr for c in checks if not c.passed and c.stderr]
    suggestions = _suggest_from_errors(errors)

    return TestReport(passed=all_passed, checks=checks, errors=errors, suggestions=suggestions)


def _suggest_from_errors(errors: list[str]) -> list[str]:
    tips: list[str] = []
    joined = " ".join(errors).lower()
    if "no module named" in joined:
        tips.append("A required module is missing. Add it to requirements.txt or fix the import path.")
    if "syntaxerror" in joined:
        tips.append("Fix the syntax error reported in stderr — likely an unbalanced quote or bad indent.")
    if "must be a valid python identifier" in joined:
        tips.append("Agent name must be a valid Python identifier — use snake_case, not kebab-case.")
    if "timeout" in joined:
        tips.append("Startup exceeded 30s — check for network calls at import time.")
    if not tips and errors:
        tips.append("See stderr for the specific failure and regenerate.")
    return tips
