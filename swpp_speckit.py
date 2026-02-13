# swpp_speckit.py
# SWPP Runner with SpecKit (spec-driven planning) + SWPP Agents (execution)
#
# SpecKit phases (via `claude -p` slash commands):
#   /speckit.constitution  → project principles
#   /speckit.specify       → feature specification (spec.md)
#   /speckit.clarify       → de-risk ambiguity in spec
#   /speckit.plan          → implementation plan (plan.md)
#   /speckit.checklist     → quality validation checklists
#   /speckit.tasks         → actionable task list (tasks.md)
#   /speckit.analyze       → cross-artifact consistency check
#   /speckit.implement     → SKIPPED (SWPP agents handle execution)
#
# Execution: SWPP AI agents (Anthropic API or CrewAI)
#
# Requires: `specify` CLI (GitHub Spec Kit) + `claude` CLI (Claude Code)
#
# Run: python swpp_speckit.py "Your feature description"

import os
import sys
import json
import re
import time
import shutil
import subprocess
import argparse
from datetime import datetime
from pathlib import Path
from textwrap import dedent

# =============================================================================
# CONFIGURATION
# =============================================================================

# PROJECT_ROOT is set dynamically based on --project flag (see main)
PROJECT_ROOT = Path.cwd()

def get_project_paths(project_root: Path) -> dict:
    """Return all project paths based on root directory."""
    return {
        "root": project_root,
        "swpp_dir": project_root / ".swpp",
        "plans_dir": project_root / ".swpp" / "plans",
        "context_file": project_root / ".swpp" / "context.md",
        "speckit_dir": project_root / ".specify",
        "claude_commands_dir": project_root / ".claude" / "commands",
        "specs_dir": project_root / "specs",
    }

# Default paths (updated when --project is used)
SWPP_DIR = PROJECT_ROOT / ".swpp"
PLANS_DIR = SWPP_DIR / "plans"
CONTEXT_FILE = SWPP_DIR / "context.md"
SPECKIT_DIR = PROJECT_ROOT / ".specify"
CLAUDE_COMMANDS_DIR = PROJECT_ROOT / ".claude" / "commands"
SPECS_DIR = PROJECT_ROOT / "specs"

FAST_MODE_TASK_LIMIT = 3
HIGH_RISK_KEYWORDS = {
    "auth", "authentication", "authorization", "permission", "permissions",
    "secret", "token", "password", "credential", "oauth", "security",
    "encryption", "decrypt", "migration", "schema", "database", "sql",
    "prod", "production", "billing", "payment", "compliance",
}

# Claude Code CLI timeout per phase (seconds)
SPECKIT_PHASE_TIMEOUT = 300  # 5 min per slash command

# Model Configuration
EXECUTOR_MODEL = os.getenv("SWPP_EXECUTOR_MODEL", "deepseek-chat")  # or "claude-sonnet-4-5-20250929"
REVIEWER_MODEL = os.getenv("SWPP_REVIEWER_MODEL", "claude-sonnet-4-5-20250929")

# Executor backend: "crewai" or "anthropic"
# crewai uses CrewAI agents, anthropic uses raw Anthropic SDK
DEFAULT_EXECUTOR_BACKEND = "anthropic"


# =============================================================================
# PREREQUISITES
# =============================================================================

def _check_cli(name: str, check_cmd: list[str]) -> bool:
    """Verify a CLI tool is installed and reachable."""
    try:
        subprocess.run(check_cmd, capture_output=True, timeout=10)
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def check_prerequisites() -> list[str]:
    """Return list of missing prerequisites."""
    missing = []
    if not _check_cli("specify", ["specify", "version"]):
        missing.append("specify (GitHub Spec Kit) — install: https://github.com/specifyit/specify")
    if not _check_cli("claude", ["claude", "--version"]):
        missing.append("claude (Claude Code CLI) — install: https://docs.anthropic.com/en/docs/claude-code")
    if not os.getenv("ANTHROPIC_API_KEY"):
        missing.append("ANTHROPIC_API_KEY environment variable")
    return missing


# =============================================================================
# PROJECT SETUP
# =============================================================================

def setup_project_directory(project_name: str, base_dir: Path = Path.home() / "projects") -> Path:
    """Create project directory and initialize basic structure.
    
    Args:
        project_name: Name of the project (e.g., "HelloWorld")
        base_dir: Parent directory where project will be created
        
    Returns:
        Path to the created/existing project directory
    """
    # Sanitize project name (remove spaces, special chars)
    safe_name = re.sub(r'[^a-zA-Z0-9_-]', '-', project_name)
    project_path = base_dir / safe_name
    
    if project_path.exists():
        print(f"   ℹ️  Project directory already exists: {project_path}")
    else:
        print(f"   📁 Creating project directory: {project_path}")
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Create basic Python project structure
        (project_path / "src").mkdir(exist_ok=True)
        (project_path / "tests").mkdir(exist_ok=True)
        (project_path / "tests" / "unit").mkdir(exist_ok=True)
        (project_path / "tests" / "integration").mkdir(exist_ok=True)
        (project_path / "tests" / "safety").mkdir(exist_ok=True)
        (project_path / "tests" / "solid").mkdir(exist_ok=True)
        
        # Create __init__.py files
        (project_path / "src" / "__init__.py").touch()
        (project_path / "tests" / "__init__.py").touch()
        (project_path / "tests" / "unit" / "__init__.py").touch()
        (project_path / "tests" / "integration" / "__init__.py").touch()
        (project_path / "tests" / "safety" / "__init__.py").touch()
        (project_path / "tests" / "solid" / "__init__.py").touch()
        
        # Initialize git if not already a repo
        if not (project_path / ".git").exists():
            print("   🔧 Initializing git repository...")
            subprocess.run(["git", "init"], cwd=project_path, capture_output=True)
            subprocess.run(["git", "checkout", "-b", "main"], cwd=project_path, capture_output=True)
        
        # Create .swpp/context.md with template
        swpp_dir = project_path / ".swpp"
        swpp_dir.mkdir(exist_ok=True)
        context_file = swpp_dir / "context.md"
        
        if not context_file.exists():
            print("   📝 Creating context.md template...")
            context_template = dedent(f"""
                # {safe_name} - Project Context
                
                ## Project Overview
                
                **Purpose**: [Describe what this project does and why it exists]
                
                **Target Users**: [Who will use this?]
                
                **Key Features**:
                - [Feature 1]
                - [Feature 2]
                - [Feature 3]
                
                ## Technical Stack
                
                **Language**: Python 3.13+
                
                **Framework**: [e.g., FastAPI, Django, Flask, or N/A for libraries]
                
                **Database**: [e.g., PostgreSQL, MySQL, SQLite, or N/A]
                
                **Key Dependencies**:
                - [Library 1]
                - [Library 2]
                
                ## Architecture & Patterns
                
                **Project Structure**:
                ```
                src/           # Application code
                tests/         # Test suites
                ```
                
                **Design Patterns**: [e.g., MVC, Repository, Service Layer]
                
                ## Coding Standards
                
                **Style Guide**: PEP 8 + type hints
                
                **Naming Conventions**:
                - Classes: PascalCase
                - Functions/variables: snake_case
                - Constants: UPPER_SNAKE_CASE
                
                **Testing Requirements**:
                - Unit tests for all business logic
                - Integration tests for API endpoints
                - Safety tests for error handling
                - SOLID principle validation
                
                ## Development Guidelines
                
                **Git Workflow**: Feature branches → main
                
                **Commit Format**: `type: description [TASK-ID]`
                - Types: feat, fix, docs, test, refactor
                
                **Documentation**: Docstrings for all public APIs
                
                ## Notes
                
                [Add any project-specific notes, constraints, or considerations]
            """).strip()
            context_file.write_text(context_template)
            print(f"   ⚠️  IMPORTANT: Edit .swpp/context.md with your project details!")
        
        print(f"   ✅ Project structure created")
    
    return project_path


# =============================================================================
# SPECKIT SCAFFOLD
# =============================================================================

def ensure_speckit_scaffold() -> bool:
    """Ensure SpecKit project scaffold exists (.specify/ and .claude/commands/)."""
    if SPECKIT_DIR.exists() and CLAUDE_COMMANDS_DIR.exists():
        print("   ✅ SpecKit scaffold already exists")
        return True

    print("   🔧 Initializing SpecKit scaffold automatically...")
    print("      (This may take 30-60s to download template from GitHub)")
    
    result = subprocess.run(
        ["specify", "init", ".", "--ai", "claude", "--here", "--force", "--no-git"],
        cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=180,
    )
    
    if result.returncode != 0:
        print(f"   ❌ specify init failed:\n{result.stderr}")
        return False

    # Verify key artefacts
    if not CLAUDE_COMMANDS_DIR.exists():
        print("   ❌ .claude/commands/ not created – specify init may have failed silently")
        return False

    print("   ✅ SpecKit scaffold created successfully")
    return True


# =============================================================================
# CLAUDE CODE SLASH COMMAND RUNNER
# =============================================================================

def run_speckit_command(
    slash_command: str,
    args: str = "",
    context: str = "",
    timeout: int = SPECKIT_PHASE_TIMEOUT,
) -> tuple[bool, str]:
    """
    Execute a SpecKit slash command via ``claude -p``.
    
    Args:
        slash_command: SpecKit command name (e.g., "speckit.specify")
        args: Feature description or command arguments
        context: Project context to inject into prompt
        timeout: Command timeout in seconds

    Returns (success, output_text).
    """
    # Build prompt with context injection
    if context:
        prompt = f"/{slash_command} CONTEXT: {args}"
    else:
        prompt = f"/{slash_command} {args}".strip()
    
    cmd = [
        "claude",
        "-p", prompt,
        "--output-format", "text",
        "--allowedTools", "Bash Read Write Edit",
    ]
    
    # Add context as environment or file if needed
    if context:
        # Write context to temp file that Claude can read
        context_temp = PROJECT_ROOT / ".swpp" / "_temp_context.md"
        context_temp.write_text(context)
    
    print(f"   ▸ claude -p \"/{slash_command} {args[:60]}{'…' if len(args) > 60 else ''}\"")
    if context:
        print(f"      (with project context: {len(context)} chars)")

    try:
        result = subprocess.run(
            cmd, cwd=PROJECT_ROOT,
            capture_output=True, text=True,
            timeout=timeout,
        )
        output = result.stdout + result.stderr
        success = result.returncode == 0
        if not success:
            print(f"   ⚠️ /{slash_command} exited with code {result.returncode}")
        return success, output
    except subprocess.TimeoutExpired:
        print(f"   ⚠️ /{slash_command} timed out after {timeout}s")
        return False, f"Timed out after {timeout}s"


# =============================================================================
# SPECKIT PLANNING PHASES
# =============================================================================

def phase_constitution(context: str = "", args: str = "") -> tuple[bool, str]:
    """Establish project governing principles via /speckit.constitution."""
    print("\n📜 SPECKIT: Establishing project constitution…")
    return run_speckit_command("speckit.constitution", args, context)


def phase_specify(feature: str, context: str = "") -> tuple[bool, str]:
    """Generate feature specification via /speckit.specify."""
    print("\n📋 SPECKIT: Generating feature specification…")
    return run_speckit_command("speckit.specify", feature, context)


def phase_clarify(context: str = "", args: str = "") -> tuple[bool, str]:
    """Clarify underspecified areas in spec via /speckit.clarify."""
    print("\n🔎 SPECKIT: Clarifying specification…")
    return run_speckit_command("speckit.clarify", args, context)


def phase_plan(context: str = "") -> tuple[bool, str]:
    """Generate implementation plan via /speckit.plan."""
    print("\n📐 SPECKIT: Generating implementation plan…")
    return run_speckit_command("speckit.plan", "", context)


def phase_checklist(context: str = "", args: str = "") -> tuple[bool, str]:
    """Generate quality checklists via /speckit.checklist."""
    print("\n✅ SPECKIT: Generating quality checklist…")
    return run_speckit_command("speckit.checklist", args, context)


def phase_tasks(context: str = "") -> tuple[bool, str]:
    """Generate actionable tasks via /speckit.tasks."""
    print("\n📝 SPECKIT: Generating actionable task list…")
    return run_speckit_command("speckit.tasks", "", context)


def phase_analyze(context: str = "") -> tuple[bool, str]:
    """Cross-artifact consistency analysis via /speckit.analyze."""
    print("\n🔬 SPECKIT: Analyzing cross-artifact consistency…")
    return run_speckit_command("speckit.analyze", "", context)


# =============================================================================
# TASK PARSING
# =============================================================================

_TASK_LINE_RE = re.compile(
    r"^- \[[ xX]?\]\s+"              # checkbox
    r"(T\d{3})"                       # task ID (T001, T002, …)
    r"(?:\s+\[P\])?"                  # optional parallel marker
    r"(?:\s+\[US\d+\])?"             # optional user-story label
    r"\s+(.+)$"                        # description
)


def _find_tasks_md() -> Path | None:
    """Locate the tasks.md generated by SpecKit inside specs/<branch>/."""
    # Try to find from current git branch
    try:
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except Exception:
        branch = ""

    if branch and (SPECS_DIR / branch / "tasks.md").exists():
        return SPECS_DIR / branch / "tasks.md"

    # Fallback: find newest tasks.md under specs/
    if SPECS_DIR.exists():
        candidates = sorted(SPECS_DIR.glob("*/tasks.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if candidates:
            return candidates[0]

    return None


def _find_spec_md() -> Path | None:
    """Locate the spec.md generated by SpecKit."""
    try:
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except Exception:
        branch = ""

    if branch and (SPECS_DIR / branch / "spec.md").exists():
        return SPECS_DIR / branch / "spec.md"

    if SPECS_DIR.exists():
        candidates = sorted(SPECS_DIR.glob("*/spec.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if candidates:
            return candidates[0]
    return None


def _find_plan_md() -> Path | None:
    """Locate the plan.md generated by SpecKit."""
    try:
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except Exception:
        branch = ""

    if branch and (SPECS_DIR / branch / "plan.md").exists():
        return SPECS_DIR / branch / "plan.md"

    if SPECS_DIR.exists():
        candidates = sorted(SPECS_DIR.glob("*/plan.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if candidates:
            return candidates[0]
    return None


def parse_tasks(tasks_md_path: Path) -> list[dict]:
    """Parse tasks.md into a list of task dicts with id, name, parallel flag."""
    content = tasks_md_path.read_text()
    tasks = []
    current_phase = ""

    for line in content.splitlines():
        # Detect phase headings
        if line.startswith("## ") or line.startswith("### "):
            current_phase = line.lstrip("#").strip()
            continue

        m = _TASK_LINE_RE.match(line.strip())
        if m:
            task_id = m.group(1)
            description = m.group(2).strip()
            is_parallel = "[P]" in line
            us_match = re.search(r"\[US(\d+)\]", line)
            user_story = f"US{us_match.group(1)}" if us_match else None

            tasks.append({
                "id": task_id,
                "name": description,
                "description": description,
                "phase": current_phase,
                "parallel": is_parallel,
                "user_story": user_story,
            })

    return tasks


# =============================================================================
# RISK DETECTION
# =============================================================================

def _detect_task_risk(task_info: dict, plan_content: str = "") -> tuple[bool, list[str]]:
    """Detect whether a task is high-risk based on metadata and plan text."""
    haystack = " ".join([
        str(task_info.get("id", "")),
        str(task_info.get("name", "")),
        str(task_info.get("description", "")),
        plan_content,
    ]).lower()

    matches = sorted(
        {kw for kw in HIGH_RISK_KEYWORDS if re.search(rf"\b{re.escape(kw)}\b", haystack)}
    )
    return (len(matches) > 0, matches)


# =============================================================================
# EXECUTION — ANTHROPIC SDK (default backend)
# =============================================================================

def _execute_task_anthropic(task_info: dict, plan_content: str, context_content: str) -> str:
    """Execute a single task using Anthropic API or DeepSeek (OpenAI-compatible)."""
    model = EXECUTOR_MODEL

    prompt = dedent(f"""\
        You are a precise developer implementing a task from an approved SpecKit plan.

        TASK: {task_info['id']} — {task_info['name']}
        DESCRIPTION: {task_info.get('description', '')}

        IMPLEMENTATION PLAN (from SpecKit):
        {plan_content}

        PROJECT STANDARDS:
        {context_content}

        RULES:
        1. ONLY create or modify files directly related to this task.
        2. Follow project standards and conventions exactly.
        3. If the plan is unclear, make the safest possible implementation choice.
        4. Output your work using the format below.

        OUTPUT FORMAT:
        === FILE: <relative-path> ===
        [complete file contents]
        === END FILE ===

        Provide ALL files you create or modify.
    """)

    # Use DeepSeek (OpenAI-compatible) if model starts with "deepseek"
    if model.startswith("deepseek"):
        from openai import OpenAI
        client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
        )
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=8192,
            temperature=0.2,
        )
        return response.choices[0].message.content
    else:
        # Use Anthropic Claude
        from anthropic import Anthropic
        client = Anthropic()
        response = client.messages.create(
            model=model,
            max_tokens=8192,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text


def _parse_files_from_response(response_text: str) -> dict[str, str]:
    """Extract file paths and contents from === FILE: ... === blocks."""
    files = {}
    pattern = re.compile(
        r"=== FILE:\s*(.+?)\s*===\s*\n(.*?)\n=== END FILE ===",
        re.DOTALL,
    )
    for match in pattern.finditer(response_text):
        filepath = match.group(1).strip()
        content = match.group(2)
        files[filepath] = content
    return files


def _write_executor_files(files: dict[str, str]) -> list[str]:
    """Write parsed files to disk, return list of written paths."""
    written = []
    for rel_path, content in files.items():
        path = PROJECT_ROOT / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        written.append(rel_path)
    return written


# =============================================================================
# EXECUTION — CREWAI BACKEND (optional)
# =============================================================================

def _execute_task_crewai(task_info: dict, plan_content: str, context_content: str) -> str:
    """Execute a single task using CrewAI agents (mirrors swpp_crew.py executor)."""
    from crewai import Agent, Task, Crew, LLM
    from crewai.tools import tool as crewai_tool

    model = EXECUTOR_MODEL

    # Use appropriate LangChain wrapper based on model
    if model.startswith("deepseek"):
        from langchain_openai import ChatOpenAI
        executor_model = ChatOpenAI(
            model=model,
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
            temperature=0.2,
        )
    else:
        from langchain_anthropic import ChatAnthropic
        executor_model = ChatAnthropic(
            model=model,
            temperature=0.2,
        )

    @crewai_tool
    def read_file(filepath: str) -> str:
        """Read contents of a file in the project."""
        path = PROJECT_ROOT / filepath
        return path.read_text() if path.exists() else f"File not found: {filepath}"

    @crewai_tool
    def write_file(filepath: str, content: str) -> str:
        """Write content to a file in the project."""
        path = PROJECT_ROOT / filepath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return f"Written: {filepath}"

    @crewai_tool
    def list_files(directory: str = "src") -> str:
        """List files in a directory."""
        path = PROJECT_ROOT / directory
        if not path.exists():
            return f"Directory not found: {directory}"
        files = [str(f.relative_to(PROJECT_ROOT)) for f in path.rglob("*") if f.is_file()]
        return "\n".join(files[:50])

    @crewai_tool
    def run_command(command: str) -> str:
        """Run a shell command."""
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60, cwd=PROJECT_ROOT)
            return result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return "Command timed out"

    executor = Agent(
        role="Execution Agent",
        goal="Implement code exactly according to approved SpecKit plans",
        backstory=dedent("""\
            You are a precise developer who implements code following SpecKit plans exactly.
            You only modify files specified in the plan. You follow project
            standards religiously.
        """),
        llm=executor_model,
        tools=[read_file, write_file, list_files, run_command],
        verbose=True,
    )

    execution_task = Task(
        description=dedent(f"""\
            Implement code according to this approved SpecKit plan:

            TASK: {task_info['id']} — {task_info['name']}

            PLAN:
            {plan_content}

            PROJECT STANDARDS:
            {context_content}

            RULES:
            1. ONLY modify files listed in the plan
            2. Follow project standards exactly
            3. After implementation, run linting if available

            Report what you created/modified.
        """),
        expected_output="Implementation report with files created/modified",
        agent=executor,
    )

    crew = Crew(agents=[executor], tasks=[execution_task], verbose=True)
    result = crew.kickoff()
    return str(result)


# =============================================================================
# TESTS & GIT
# =============================================================================

def _run_tests(task_id: str, fast_fail: bool = False) -> dict:
    """Run the project test suite. Returns dict with passed, summary, details."""
    venv_python = str(PROJECT_ROOT / ".venv" / "bin" / "python")
    if not Path(venv_python).exists():
        venv_python = "python"

    test_commands = [
        ("unit",        f"{venv_python} -m pytest tests/unit/ -v --tb=short"),
        ("integration", f"{venv_python} -m pytest tests/integration/ -v --tb=short"),
        ("safety",      f"{venv_python} -m pytest tests/safety/ -v --tb=short"),
        ("solid",       f"{venv_python} -m pytest tests/solid/ -v --tb=short"),
    ]

    results = {}
    all_passed = True
    lines = [f"\n🧪 Running tests for {task_id}…\n"]

    for name, cmd in test_commands:
        try:
            res = subprocess.run(cmd, shell=True, cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            res = type("R", (), {"returncode": 1, "stdout": "", "stderr": "Timed out"})()

        passed = res.returncode == 0 or "passed" in getattr(res, "stdout", "").lower()
        results[name] = {"passed": passed, "output": getattr(res, "stdout", "") + getattr(res, "stderr", "")}
        lines.append(f"  {name}: {'✅ PASS' if passed else '❌ FAIL'}")

        if not passed:
            all_passed = False
            if fast_fail:
                lines.append("  ⚡ Fast mode: stopping at first failure")
                break

    lines.append(f"\n{'✅ All tests passed!' if all_passed else '❌ Some tests failed'}\n")
    return {"passed": all_passed, "summary": "\n".join(lines), "details": results}


def _git_commit(message: str) -> str:
    """Stage all changes and commit."""
    subprocess.run(["git", "add", "-A"], cwd=PROJECT_ROOT)
    result = subprocess.run(["git", "commit", "-m", message], cwd=PROJECT_ROOT, capture_output=True, text=True)
    return result.stdout + result.stderr


def _get_committed_tasks() -> set[str]:
    """Return set of task IDs already committed (format: feat: ... [TXXX])."""
    result = subprocess.run(
        ["git", "log", "--oneline", "-n", "100"],
        cwd=PROJECT_ROOT, capture_output=True, text=True,
    )
    committed = set()
    for line in result.stdout.splitlines():
        m = re.search(r"\[(T\d{3})\]", line)
        if m:
            committed.add(m.group(1))
    return committed


# =============================================================================
# REVIEW
# =============================================================================

def _review_task_anthropic(task_info: dict, plan_content: str, context_content: str) -> str:
    """Review implementation of a single task using Claude Sonnet."""
    from anthropic import Anthropic

    client = Anthropic()
    model = REVIEWER_MODEL

    prompt = dedent(f"""\
        Review the implementation of task {task_info['id']}: {task_info['name']}.

        ORIGINAL PLAN:
        {plan_content}

        PROJECT STANDARDS:
        {context_content}

        REVIEW CHECKLIST:
        1. Does implementation match the plan?
        2. Are project standards followed?
        3. Is error handling adequate?
        4. Are there any bugs or edge cases missed?
        5. Is the code clean and maintainable?

        OUTPUT: PASS or FAIL with issues found and suggestions.
    """)

    response = client.messages.create(
        model=model,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def _review_task_crewai(task_info: dict, plan_content: str, context_content: str) -> str:
    """Review implementation of a single task using CrewAI reviewer agent."""
    from crewai import Agent, Task, Crew

    model = REVIEWER_MODEL

    # Reviewer always uses Claude (from REVIEWER_MODEL)
    from langchain_anthropic import ChatAnthropic
    reviewer_model = ChatAnthropic(
        model=model,
        temperature=0.1,  # Low temperature for consistent review
    )

    reviewer = Agent(
        role="Code Reviewer",
        goal="Ensure code quality, adherence to standards, and identify bugs",
        backstory=dedent("""\
            You are a meticulous code reviewer with expertise in software quality.
            You verify implementations match approved plans, follow project standards,
            and have proper error handling. You catch edge cases and maintainability issues.
        """),
        llm=reviewer_model,
        tools=[],  # Reviewer doesn't need file tools - reviews what was already committed
        verbose=True,
    )

    review_task = Task(
        description=dedent(f"""\
            Review the implementation of task {task_info['id']}: {task_info['name']}.

            ORIGINAL PLAN:
            {plan_content}

            PROJECT STANDARDS:
            {context_content}

            REVIEW CHECKLIST:
            1. Does implementation match the plan?
            2. Are project standards followed?
            3. Is error handling adequate?
            4. Are there any bugs or edge cases missed?
            5. Is the code clean and maintainable?

            OUTPUT: Start with "PASS" or "FAIL", then provide detailed findings and suggestions.
        """),
        expected_output="Review verdict (PASS/FAIL) with detailed findings",
        agent=reviewer,
    )

    crew = Crew(agents=[reviewer], tasks=[review_task], verbose=True)
    result = crew.kickoff()
    return str(result)


# =============================================================================
# TELEMETRY
# =============================================================================

def _write_telemetry(feature: str, telemetry: dict) -> Path:
    """Persist run telemetry to .swpp/."""
    SWPP_DIR.mkdir(exist_ok=True)
    path = SWPP_DIR / f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    payload = {"feature": feature, "generated_at": datetime.now().isoformat(), **telemetry}
    path.write_text(json.dumps(payload, indent=2))
    return path


# =============================================================================
# MAIN ORCHESTRATOR
# =============================================================================

def run_swpp_speckit(
    feature: str,
    *,
    fast_mode: bool = False,
    auto_approve: bool = False,
    skip_review: bool = False,
    force_auto_approve: bool = False,
    executor_backend: str = DEFAULT_EXECUTOR_BACKEND,
    mode_label: str = "STANDARD",
    skip_constitution: bool = False,
    skip_clarify: bool = False,
    skip_checklist: bool = False,
    skip_analyze: bool = False,
    context_file: Path | None = None,
):
    run_started = time.perf_counter()
    telemetry: dict = {
        "runner": "swpp_speckit",
        "mode": mode_label,
        "executor_backend": executor_backend,
        "phase_seconds": {},
        "tasks": [],
        "checkpoint": {},
        "summary": {},
    }

    print("\n" + "=" * 60)
    print("SWPP-SPECKIT AUTOMATIC EXECUTION")
    print(f"Feature: {feature}")
    print(f"Mode: {mode_label}  |  Executor: {executor_backend}")
    print("=" * 60)

    # ------------------------------------------------------------------
    # STEP 0: Prerequisites
    # ------------------------------------------------------------------
    missing = check_prerequisites()
    if missing:
        print("\n❌ Missing prerequisites:")
        for m in missing:
            print(f"   • {m}")
        sys.exit(1)

    # ------------------------------------------------------------------
    # STEP 1: Ensure SpecKit scaffold
    # ------------------------------------------------------------------
    print("\n🔧 Checking SpecKit scaffold…")
    if not ensure_speckit_scaffold():
        sys.exit(1)

    # ------------------------------------------------------------------
    # STEP 1.5: Load and validate context file
    # ------------------------------------------------------------------
    # Use custom context file if specified, otherwise default
    context_file_path = context_file if context_file else CONTEXT_FILE
    
    if not context_file_path.exists():
        print("\n" + "=" * 60)
        print("❌ REQUIRED: Project context file not found")
        print("=" * 60)
        print(f"\nContext file not found: {context_file_path}")
        print("\nCreate a context file with:")
        print("  • Project purpose and goals")
        print("  • Tech stack (language, framework, database)")
        print("  • Architecture and design patterns")
        print("  • Coding standards and naming conventions")
        print("  • Testing requirements")
        print("\nThen run with: --context <your-file.md>")
        print("\nFor new projects, use --project flag to auto-generate template.")
        print("=" * 60)
        sys.exit(1)
    
    context_content = context_file_path.read_text()
    try:
        display_path = context_file_path.relative_to(PROJECT_ROOT)
    except ValueError:
        display_path = context_file_path
    print(f"   ✅ Loaded context: {display_path} ({len(context_content)} chars)")

    # ------------------------------------------------------------------
    # STEP 2: SpecKit planning phases (with context injection)
    # ------------------------------------------------------------------
    phase_start = time.perf_counter()
    speckit_phases_run: list[str] = []

    # 2a: /speckit.constitution → .specify/memory/constitution.md
    if not skip_constitution:
        ok, output = phase_constitution(context_content)
        if not ok:
            print(f"\n⚠️ Constitution phase failed (non-fatal). Output:\n{output[:500]}")
        else:
            speckit_phases_run.append("constitution")
            print("   ✅ Constitution established")
    else:
        print("\n📜 SPECKIT: Skipping /speckit.constitution")

    # 2b: /speckit.specify → spec.md
    ok, output = phase_specify(feature, context_content)
    if not ok:
        print(f"\n❌ Specification phase failed. Output:\n{output[:1000]}")
        sys.exit(1)

    spec_path = _find_spec_md()
    if spec_path:
        print(f"   ✅ Spec: {spec_path.relative_to(PROJECT_ROOT)}")
        speckit_phases_run.append("specify")
    else:
        print("   ⚠️ spec.md not found after /speckit.specify — continuing anyway")

    # 2c: /speckit.clarify → refine spec.md
    if not skip_clarify:
        ok, output = phase_clarify(context_content)
        if not ok:
            print(f"\n⚠️ Clarify phase failed (non-fatal). Output:\n{output[:500]}")
        else:
            speckit_phases_run.append("clarify")
            print("   ✅ Spec clarified")
    else:
        print("\n🔎 SPECKIT: Skipping /speckit.clarify")

    # 2d: /speckit.plan → plan.md
    ok, output = phase_plan(context_content)
    if not ok:
        print(f"\n❌ Planning phase failed. Output:\n{output[:1000]}")
        sys.exit(1)

    plan_path = _find_plan_md()
    if plan_path:
        print(f"   ✅ Plan: {plan_path.relative_to(PROJECT_ROOT)}")
        speckit_phases_run.append("plan")
    else:
        print("   ⚠️ plan.md not found after /speckit.plan — continuing anyway")

    # 2e: /speckit.checklist → quality validation
    if not skip_checklist:
        ok, output = phase_checklist(context_content)
        if not ok:
            print(f"\n⚠️ Checklist phase failed (non-fatal). Output:\n{output[:500]}")
        else:
            speckit_phases_run.append("checklist")
            print("   ✅ Quality checklist generated")
    else:
        print("\n✅ SPECKIT: Skipping /speckit.checklist")

    # 2f: /speckit.tasks → tasks.md
    ok, output = phase_tasks(context_content)
    if not ok:
        print(f"\n❌ Task generation failed. Output:\n{output[:1000]}")
        sys.exit(1)

    tasks_md = _find_tasks_md()
    if not tasks_md:
        print("\n❌ tasks.md not found after /speckit.tasks. Cannot proceed.")
        sys.exit(1)

    print(f"   ✅ Tasks: {tasks_md.relative_to(PROJECT_ROOT)}")
    speckit_phases_run.append("tasks")

    # 2g: /speckit.analyze → cross-artifact consistency check
    if not skip_analyze:
        ok, output = phase_analyze(context_content)
        if not ok:
            print(f"\n⚠️ Analyze phase failed (non-fatal). Output:\n{output[:500]}")
        else:
            speckit_phases_run.append("analyze")
            print("   ✅ Cross-artifact analysis complete")
    else:
        print("\n🔬 SPECKIT: Skipping /speckit.analyze")

    telemetry["phase_seconds"]["speckit_planning"] = round(time.perf_counter() - phase_start, 3)
    telemetry["speckit_phases_run"] = speckit_phases_run

    # ------------------------------------------------------------------
    # STEP 3: Parse tasks
    # ------------------------------------------------------------------
    tasks = parse_tasks(tasks_md)

    if not tasks:
        print(f"\n❌ No tasks parsed from {tasks_md}. Check tasks.md format.")
        sys.exit(1)

    if fast_mode and len(tasks) > FAST_MODE_TASK_LIMIT:
        tasks = tasks[:FAST_MODE_TASK_LIMIT]
        print(f"⚡ Fast mode: limited to first {FAST_MODE_TASK_LIMIT} tasks")

    print(f"\n✅ Parsed {len(tasks)} tasks:")
    for t in tasks:
        marker = " [P]" if t["parallel"] else ""
        us = f" [{t['user_story']}]" if t.get("user_story") else ""
        print(f"   {t['id']}{marker}{us}: {t['name']}")

    # Load plan content for executor context (context_content already loaded earlier)
    plan_content = plan_path.read_text() if plan_path and plan_path.exists() else ""

    # Risk detection
    risk_profiles: dict[str, dict] = {}
    for t in tasks:
        is_risky, signals = _detect_task_risk(t, plan_content)
        risk_profiles[t["id"]] = {"is_high_risk": is_risky, "signals": signals}

    high_risk_tasks = [t for t in tasks if risk_profiles[t["id"]]["is_high_risk"]]

    # ------------------------------------------------------------------
    # STEP 4: Checkpoint
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("🔍 CHECKPOINT: Review SpecKit artefacts")
    print("=" * 60)

    if spec_path:
        print(f"   📄 {spec_path.relative_to(PROJECT_ROOT)}")
    if plan_path:
        print(f"   📄 {plan_path.relative_to(PROJECT_ROOT)}")
    print(f"   📄 {tasks_md.relative_to(PROJECT_ROOT)}")

    if high_risk_tasks:
        print("\n   ⚠️ High-risk tasks detected:")
        for t in high_risk_tasks:
            signals = ", ".join(risk_profiles[t["id"]]["signals"][:5])
            print(f"   - {t['id']}: {t['name']} ({signals})")

    checkpoint_start = time.perf_counter()
    if auto_approve and not (high_risk_tasks and not force_auto_approve):
        print("\n⚡ Auto-approved checkpoint")
        telemetry["checkpoint"] = {"auto_approved": True, "high_risk_task_count": len(high_risk_tasks)}
    else:
        if auto_approve and high_risk_tasks and not force_auto_approve:
            print("\n⚠️ Auto-approve paused because high-risk tasks were detected.")
        approval = input("\nApprove and continue execution? [y/n]: ").strip().lower()
        if approval not in ("y", "yes", ""):
            print("❌ Execution cancelled.")
            telemetry["checkpoint"] = {"auto_approved": False, "approved": False}
            telemetry["phase_seconds"]["checkpoint"] = round(time.perf_counter() - checkpoint_start, 3)
            telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
            _write_telemetry(feature, telemetry)
            return
        telemetry["checkpoint"] = {"auto_approved": False, "approved": True, "high_risk_task_count": len(high_risk_tasks)}

    telemetry["phase_seconds"]["checkpoint"] = round(time.perf_counter() - checkpoint_start, 3)

    # ------------------------------------------------------------------
    # STEP 5: Execution (SWPP agents — NOT Claude Code)
    # ------------------------------------------------------------------
    print(f"\n⚡ PHASE 4: Executing tasks via SWPP {executor_backend} agents…")

    committed_tasks = _get_committed_tasks()
    if committed_tasks:
        print(f"   ⏭️  Already committed: {', '.join(sorted(committed_tasks))}")

    execute_fn = _execute_task_crewai if executor_backend == "crewai" else _execute_task_anthropic
    exec_phase_start = time.perf_counter()

    for task_info in tasks:
        tid = task_info["id"]

        if tid in committed_tasks:
            print(f"\n   ⏭️  Skipping {tid} (already committed)")
            telemetry["tasks"].append({"task_id": tid, "skipped": True, "reason": "already_committed"})
            continue

        print(f"\n   Executing {tid}: {task_info['name']}…")

        task_metrics: dict = {
            "task_id": tid,
            "name": task_info["name"],
            "high_risk": risk_profiles[tid]["is_high_risk"],
            "risk_signals": risk_profiles[tid]["signals"],
            "skipped": False,
        }

        exec_start = time.perf_counter()
        try:
            result_text = execute_fn(task_info, plan_content, context_content)
        except Exception as e:
            print(f"   ❌ Executor error for {tid}: {e}")
            task_metrics["execution_seconds"] = round(time.perf_counter() - exec_start, 3)
            task_metrics["committed"] = False
            task_metrics["error"] = str(e)
            telemetry["tasks"].append(task_metrics)
            telemetry["phase_seconds"]["execute_and_test"] = round(time.perf_counter() - exec_phase_start, 3)
            telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
            _write_telemetry(feature, telemetry)
            return

        task_metrics["execution_seconds"] = round(time.perf_counter() - exec_start, 3)

        # For anthropic backend, parse and write files from response
        if executor_backend == "anthropic":
            files = _parse_files_from_response(result_text)
            if files:
                written = _write_executor_files(files)
                print(f"   📁 Wrote {len(written)} file(s): {', '.join(written)}")
            else:
                print(f"   ⚠️ No === FILE: === blocks found in executor response for {tid}")

        # Also copy/sync plan to .swpp/plans/ for consistency with other runners
        PLANS_DIR.mkdir(parents=True, exist_ok=True)
        (PLANS_DIR / f"{tid}.md").write_text(
            f"# {tid}: {task_info['name']}\n\n"
            f"*Source: SpecKit plan*\n\n"
            f"## Task Description\n{task_info.get('description', '')}\n"
        )

        # Tests
        print(f"\n   🧪 Running tests for {tid}…")
        fast_fail = fast_mode and not task_metrics["high_risk"]
        task_metrics["test_strategy"] = "fast-fail" if fast_fail else "strict"
        test_start = time.perf_counter()
        test_result = _run_tests(tid, fast_fail=fast_fail)
        task_metrics["tests_seconds"] = round(time.perf_counter() - test_start, 3)
        task_metrics["tests_passed"] = test_result["passed"]
        print(test_result["summary"])

        # Commit only if tests pass
        if test_result["passed"]:
            commit_msg = f"feat: {task_info['name']} [{tid}]"
            _git_commit(commit_msg)
            print(f"   ✅ {tid} committed")
            task_metrics["committed"] = True
        else:
            print(f"   ❌ {tid} tests failed. Stopping execution.")
            for name, detail in test_result["details"].items():
                if not detail["passed"]:
                    print(f"\n   {name} output:\n{detail['output'][:500]}")
            task_metrics["committed"] = False
            telemetry["tasks"].append(task_metrics)
            telemetry["phase_seconds"]["execute_and_test"] = round(time.perf_counter() - exec_phase_start, 3)
            telemetry["summary"] = {"status": "failed_tests", "failed_task": tid}
            telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
            _write_telemetry(feature, telemetry)
            return

        telemetry["tasks"].append(task_metrics)

    telemetry["phase_seconds"]["execute_and_test"] = round(time.perf_counter() - exec_phase_start, 3)

    # ------------------------------------------------------------------
    # STEP 6: Review
    # ------------------------------------------------------------------
    review_results = []
    if skip_review:
        print("\n🔎 PHASE 5: Review skipped")
        telemetry["phase_seconds"]["review"] = 0.0
    else:
        print("\n🔎 PHASE 5: Reviewing implementation…")
        review_start = time.perf_counter()
        all_committed = _get_committed_tasks()
        newly_committed = all_committed - committed_tasks

        review_fn = _review_task_crewai if executor_backend == "crewai" else _review_task_anthropic

        for task_info in tasks:
            tid = task_info["id"]
            if tid not in newly_committed:
                continue
            try:
                review_text = review_fn(task_info, plan_content, context_content)
                review_results.append((tid, review_text))
            except Exception as e:
                review_results.append((tid, f"Review error: {e}"))

        telemetry["phase_seconds"]["review"] = round(time.perf_counter() - review_start, 3)

    # ------------------------------------------------------------------
    # STEP 7: Summary
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("✨ SWPP-SPECKIT EXECUTION COMPLETE")
    print("=" * 60)
    print(f"\nFeature: {feature}")
    print(f"Tasks completed: {len([t for t in telemetry['tasks'] if t.get('committed')])}/{len(tasks)}")
    print(f"High-risk tasks: {len(high_risk_tasks)}")

    if review_results:
        print("\nReview Summary:")
        for tid, result in review_results:
            status = "✅ PASS" if "PASS" in result.upper() else "⚠️ NEEDS ATTENTION"
            print(f"   {tid}: {status}")

    telemetry["summary"] = {
        "status": "completed",
        "tasks_total": len(tasks),
        "tasks_committed": len([t for t in telemetry["tasks"] if t.get("committed")]),
        "high_risk_task_count": len(high_risk_tasks),
        "reviews_completed": len(review_results),
    }
    telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
    metrics_path = _write_telemetry(feature, telemetry)

    print("\n📁 Artefacts:")
    if spec_path:
        print(f"   Spec:      {spec_path.relative_to(PROJECT_ROOT)}")
    if plan_path:
        print(f"   Plan:      {plan_path.relative_to(PROJECT_ROOT)}")
    print(f"   Tasks:     {tasks_md.relative_to(PROJECT_ROOT)}")
    print(f"   SWPP plans: .swpp/plans/")
    print(f"   Commits:   git log --oneline -n {len(tasks)}")
    print(f"   Telemetry: {metrics_path}")


# =============================================================================
# CLI
# =============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="SWPP with SpecKit planning + SWPP agent execution",
        epilog="Planning uses SpecKit (via claude -p). Execution uses SWPP AI agents.",
    )
    parser.add_argument("feature", nargs="+", help="Feature description")
    parser.add_argument(
        "--project", type=str,
        help="Project name (creates new directory in ~/projects/<name> if doesn't exist)"
    )
    parser.add_argument(
        "--project-dir", type=str,
        help="Custom base directory for projects (default: ~/projects)"
    )
    parser.add_argument(
        "--context", type=str,
        help="Path to project context file (default: .swpp/context.md)"
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--fast", action="store_true",
        help="Lean planning, auto-approve, skip review",
    )
    mode_group.add_argument(
        "--balanced", action="store_true",
        help="Lean planning, auto-approve, keep review",
    )

    parser.add_argument("--auto-approve", action="store_true", help="Skip checkpoint prompt")
    parser.add_argument("--force-auto-approve", action="store_true", help="Auto-approve even for high-risk tasks")
    parser.add_argument("--skip-review", action="store_true", help="Skip review phase")
    parser.add_argument(
        "--executor", choices=["anthropic", "crewai"], default=DEFAULT_EXECUTOR_BACKEND,
        help=f"Executor backend (default: {DEFAULT_EXECUTOR_BACKEND})",
    )

    # SpecKit optional phase toggles
    parser.add_argument("--skip-constitution", action="store_true", help="Skip /speckit.constitution phase")
    parser.add_argument("--skip-clarify", action="store_true", help="Skip /speckit.clarify phase")
    parser.add_argument("--skip-checklist", action="store_true", help="Skip /speckit.checklist phase")
    parser.add_argument("--skip-analyze", action="store_true", help="Skip /speckit.analyze phase")

    args = parser.parse_args()
    feature = " ".join(args.feature)

    # Setup project directory if --project flag is used
    if args.project:
        base_dir = Path(args.project_dir) if args.project_dir else Path.home() / "projects"
        project_path = setup_project_directory(args.project, base_dir)
        
        # Change working directory to project
        import os
        os.chdir(project_path)
        
        print(f"\n📂 Working in project: {project_path}\n")

    fast_mode = args.fast or args.balanced
    mode_label = "FAST" if args.fast else "BALANCED" if args.balanced else "STANDARD"
    auto_approve = args.auto_approve or fast_mode
    skip_review = args.skip_review or args.fast

    # In fast mode, skip optional enhancement phases by default
    skip_constitution = args.skip_constitution or args.fast
    skip_clarify = args.skip_clarify or args.fast
    skip_checklist = args.skip_checklist or args.fast
    skip_analyze = args.skip_analyze or args.fast
    
    # Determine context file path
    context_file_path = None
    if args.context:
        context_file_path = Path(args.context)
        if not context_file_path.is_absolute():
            context_file_path = PROJECT_ROOT / context_file_path

    run_swpp_speckit(
        feature,
        fast_mode=fast_mode,
        auto_approve=auto_approve,
        skip_review=skip_review,
        force_auto_approve=args.force_auto_approve,
        executor_backend=args.executor,
        mode_label=mode_label,
        skip_constitution=skip_constitution,
        skip_clarify=skip_clarify,
        skip_checklist=skip_checklist,
        skip_analyze=skip_analyze,
        context_file=context_file_path,
    )
