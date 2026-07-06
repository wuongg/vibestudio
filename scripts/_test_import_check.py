import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.agents.heuristics import heuristic_architect, heuristic_plan
from backend.skills.code_generation import generate_adk_code
from backend.skills.sandbox_test import run_all_checks

spec = heuristic_architect(heuristic_plan("read gmail post slack"))
project = generate_adk_code(spec)

with tempfile.TemporaryDirectory() as td:
    report = run_all_checks(project, Path(td))
    print("passed:", report.passed)
    for chk in report.checks:
        print(f"  {chk.name}: {'OK' if chk.passed else 'FAIL'} — {chk.detail[:200]}")
        if chk.stderr:
            print(f"    stderr: {chk.stderr[:500]}")
