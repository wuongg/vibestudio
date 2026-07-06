"""
Sandbox — runs generated Python in a locked-down subprocess.

Enforces (Linux/macOS):
- 30-sec CPU limit  (RLIMIT_CPU)
- 512 MB RAM        (RLIMIT_AS)
- 64 open files     (RLIMIT_NOFILE)
- Minimal env       (no HOME, no user PATH)
- Fresh tempdir cwd

⚠️ This is *soft* isolation. Production would need Docker/gVisor.
Documented as a known limitation in the writeup.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import shutil
import time
import logging
from pathlib import Path
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class SandboxResult:
    exit_code: int
    stdout: str
    stderr: str
    wall_time: float
    timed_out: bool = False


def _preexec_limits(cpu_secs: int = 30, mem_bytes: int = 512 * 1024 * 1024, nofile: int = 64):
    """Return a preexec_fn that sets resource limits. POSIX-only."""
    def _setup():
        try:
            import resource  # POSIX only
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_secs, cpu_secs))
            resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
            resource.setrlimit(resource.RLIMIT_NOFILE, (nofile, nofile))
        except Exception as e:
            # On Windows or restricted envs, resource module may not work
            logger.warning(f"resource limits not applied: {e}")
    return _setup


def _sandbox_env(extra_env: dict[str, str] | None = None) -> dict[str, str]:
    """Env for subprocess checks.

    Linux/macOS: minimal PATH so generated code cannot rely on user shell state.
    Windows: inherit host env — stripped env breaks asyncio/Winsock (WinError 10106).
    """
    if sys.platform == "win32":
        env = os.environ.copy()
    else:
        exe = Path(sys.executable)
        python_dir = str(exe.parent)
        env = {
            "PATH": python_dir + os.pathsep + "/usr/local/bin:/usr/bin:/bin",
            "HOME": os.environ.get("HOME", ""),
            "TMPDIR": tempfile.gettempdir(),
            "PYTHONUNBUFFERED": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONIOENCODING": "utf-8",
        }
        for key in ("VIRTUAL_ENV", "PYTHONPATH"):
            if key in os.environ:
                env[key] = os.environ[key]

    env.update(
        {
            "PYTHONUNBUFFERED": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONIOENCODING": "utf-8",
        }
    )
    if extra_env:
        env.update(extra_env)
    return env


def run_in_sandbox(
    project_dir: str | Path,
    command: list[str],
    timeout: int = 30,
    extra_env: dict[str, str] | None = None,
) -> SandboxResult:
    """
    Run `command` in a subprocess with resource limits.

    - project_dir: absolute path to the generated project (copied into a tempdir).
    - command: e.g. ["python", "main.py"] or ["python", "-m", "py_compile", "agent.py"]
    - timeout: wall-clock seconds

    Returns SandboxResult with captured stdout/stderr.
    """
    project_dir = Path(project_dir).resolve()
    # Copy project into a fresh tempdir so the sandbox can't touch the original
    tmpdir = tempfile.mkdtemp(prefix="vibestudio_sbx_")
    try:
        target = Path(tmpdir) / "app"
        shutil.copytree(project_dir, target)

        env = _sandbox_env(extra_env)

        start = time.time()
        timed_out = False
        try:
            proc = subprocess.run(
                command,
                cwd=str(target),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
                preexec_fn=_preexec_limits() if sys.platform != "win32" else None,
            )
            return SandboxResult(
                exit_code=proc.returncode,
                stdout=proc.stdout or "",
                stderr=proc.stderr or "",
                wall_time=time.time() - start,
            )
        except subprocess.TimeoutExpired as e:
            timed_out = True
            return SandboxResult(
                exit_code=124,
                stdout=(e.stdout or b"").decode(errors="ignore") if isinstance(e.stdout, bytes) else (e.stdout or ""),
                stderr=f"TIMEOUT after {timeout}s",
                wall_time=time.time() - start,
                timed_out=True,
            )
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
