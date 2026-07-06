# 🧪 Spec 04 — CriticAgent

**File:** `backend/agents/critic.py`
**Model:** `gemini-2.0-flash-exp`
**Job:** Sandbox-test the generated project and produce a `TestReport`. If it fails, hand back to CoderAgent with fix suggestions (max 2 retries).

---

## Input

`GeneratedProject` from CoderAgent.

## Output

`TestReport`:

```json
{
  "passed": true,
  "checks": [
    {"name": "syntax", "passed": true, "detail": "All 4 py files compile"},
    {"name": "imports", "passed": true, "detail": "All imports resolved"},
    {"name": "startup", "passed": true, "detail": "root_agent instantiated in 1.2s"},
    {"name": "smoke_test", "passed": true, "detail": "Test prompt returned non-empty response"}
  ],
  "errors": [],
  "suggestions": []
}
```

---

## The 4 checks (must all run)

| # | Check | How |
|---|---|---|
| 1 | **Syntax** | `python -m py_compile` on every `.py` file |
| 2 | **Imports** | `python -c "import agent"` in a fresh sandbox with requirements installed |
| 3 | **Startup** | Instantiate `root_agent` and confirm no exception |
| 4 | **Smoke test** | Send a canned test prompt from the spec's `user_inputs`, expect any non-empty response within 30s |

All 4 run inside the sandbox from `backend/security/sandbox.py`.

---

## System instruction

```
You are the Critic sub-agent of VibeStudio. Your job: validate a generated agent project.

Run all 4 required checks by calling the `run_check` tool for each. Then call
`compile_report` to produce a TestReport JSON.

If any check fails:
- Analyse the error message
- Produce a concrete, actionable `suggestions` list (e.g. "Missing import: add `from tools import fetch_url` to agent.py line 5")
- Set passed=False

If all checks pass, set passed=True.

Output ONLY the TestReport JSON.
```

---

## Tools

```python
@tool
def run_check(check_name: Literal["syntax","imports","startup","smoke_test"],
              project_dir: str) -> dict:
    """Run one check inside the sandbox. Returns {passed: bool, detail: str, stderr: str}."""

@tool
def compile_report(check_results: list[dict]) -> TestReport:
    """Aggregate results into a TestReport."""
```

---

## Retry loop (implemented in root_agent, not here)

Pseudocode in `root_agent.py`:

```python
for attempt in range(3):
    project = coder_agent.run(spec)
    report = critic_agent.run(project)
    if report.passed:
        break
    # Feed suggestions back to CoderAgent as additional context
    spec.retry_context = report.suggestions
else:
    yield {"status": "error", "message": "Could not pass validation after 3 attempts"}
```

---

## Streaming events

```python
yield {"agent": "CriticAgent", "status": "working", "message": "Check 1/4: syntax..."}
yield {"agent": "CriticAgent", "status": "working", "message": "Check 2/4: imports... ✅"}
yield {"agent": "CriticAgent", "status": "working", "message": "Check 3/4: startup... ❌ (see suggestion)"}
yield {"agent": "CriticAgent", "status": "done", "message": "3/4 passed, retrying CoderAgent"}
```
