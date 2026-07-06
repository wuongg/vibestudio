"""End-to-end deterministic pipeline test."""
import ast
from backend.agents.heuristics import heuristic_plan, heuristic_architect
from backend.skills.code_generation import generate_adk_code


def test_generated_files_parse_as_python():
    spec = heuristic_plan("Summarize my Gmail into a daily Slack standup")
    spec = heuristic_architect(spec)
    project = generate_adk_code(spec)
    # every .py file must be valid Python
    for fname, contents in project.files.items():
        if fname.endswith(".py"):
            ast.parse(contents, filename=fname)


def test_generated_tools_py_has_import_fallback():
    spec = heuristic_plan("Summarize my Gmail into a daily Slack standup")
    spec = heuristic_architect(spec)
    project = generate_adk_code(spec)
    tools_src = project.files["tools.py"]
    assert "except ImportError" in tools_src
    ast.parse(tools_src, filename="tools.py")


def test_agent_node_name_is_valid_python_identifier():
    spec = heuristic_plan("read gmail post slack")
    spec = heuristic_architect(spec)
    project = generate_adk_code(spec)
    agent_src = project.files["agent.py"]
    assert "name='read_gmail_post_slack'" in agent_src or 'name="read_gmail_post_slack"' in agent_src


def test_generated_project_has_required_files():
    spec = heuristic_plan("simple test agent")
    spec = heuristic_architect(spec)
    project = generate_adk_code(spec)
    required = {"README.md", "requirements.txt", ".env.example", "main.py", "agent.py", "tools.py", "tests/test_agent.py"}
    assert required.issubset(project.files.keys())
