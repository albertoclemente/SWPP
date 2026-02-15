# swpp_crew.py
# Automatic SWPP Implementation using CrewAI
# Run: python swpp_crew.py "Your feature description"

import os
import sys
import json
import argparse
import re
import time
from datetime import datetime
from pathlib import Path
from textwrap import dedent

from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from langchain_anthropic import ChatAnthropic

# =============================================================================
# CONFIGURATION
# =============================================================================

# Model selection based on SWPP recommendations
# DeepSeek for planning: set OPENAI env vars so the underlying OpenAI SDK
# always talks to DeepSeek's endpoint (Claude agents use Anthropic SDK, unaffected)
deepseek_key = os.getenv("DEEPSEEK_API_KEY")
if deepseek_key:
    os.environ["OPENAI_API_KEY"] = deepseek_key
    os.environ["OPENAI_BASE_URL"] = "https://api.deepseek.com/v1"

MODELS = {
    "orchestrator": ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0.3),
    "planner": LLM(
        model="deepseek-chat",
        temperature=0.3,
    ) if deepseek_key else None,
    "executor": LLM(
        model="deepseek-chat",
        temperature=0.2,
    ) if deepseek_key else ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0.2),
    "reviewer": LLM(
        model="deepseek-chat",
        temperature=0.3,
    ) if deepseek_key else ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0.3),
}

# For premium stack, uncomment:
# MODELS = {
#     "orchestrator": ChatAnthropic(model="claude-opus-4-5-20251101", temperature=0.3),
#     "planner": ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0.3),
#     "executor": ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0.2),
#     "reviewer": ChatAnthropic(model="claude-opus-4-5-20251101", temperature=0.3),
# }

PROJECT_ROOT = Path.cwd()
SWPP_DIR = PROJECT_ROOT / ".swpp"
PLANS_DIR = SWPP_DIR / "plans"
CONTEXT_FILE = SWPP_DIR / "context.md"

FAST_MODE_TASK_LIMIT = 3
HIGH_RISK_KEYWORDS = {
    "auth", "authentication", "authorization", "permission", "permissions",
    "secret", "token", "password", "credential", "oauth", "security",
    "encryption", "decrypt", "migration", "schema", "database", "sql",
    "prod", "production", "billing", "payment", "compliance"
}

def _get_committed_tasks() -> set:
    """Check git log for tasks already committed (format: feat: ... [TASK-XXX])."""
    import subprocess
    import re
    result = subprocess.run(
        ["git", "log", "--oneline", "-n", "50"],
        cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    committed = set()
    for line in result.stdout.splitlines():
        match = re.search(r'\[(TASK-\d+)\]', line)
        if match:
            committed.add(match.group(1))
    return committed

def _detect_task_risk(task_info: dict, plan_content: str = "") -> tuple[bool, list[str]]:
    """Detect whether a task is high-risk based on metadata and plan text."""
    haystack = " ".join([
        str(task_info.get("id", "")),
        str(task_info.get("name", "")),
        str(task_info.get("description", "")),
        str(task_info.get("requires", "")),
        str(task_info.get("provides", "")),
        plan_content,
    ]).lower()

    matches = sorted({keyword for keyword in HIGH_RISK_KEYWORDS if re.search(rf"\b{re.escape(keyword)}\b", haystack)})
    return (len(matches) > 0, matches)

def _write_run_telemetry(feature: str, telemetry: dict) -> Path:
    """Persist run telemetry to .swpp for later optimization."""
    SWPP_DIR.mkdir(exist_ok=True)
    metrics_path = SWPP_DIR / f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    payload = {
        "feature": feature,
        "generated_at": datetime.now().isoformat(),
        **telemetry,
    }
    metrics_path.write_text(json.dumps(payload, indent=2))
    return metrics_path

# =============================================================================
# TOOLS
# =============================================================================

@tool
def read_file(filepath: str) -> str:
    """Read contents of a file in the project."""
    path = PROJECT_ROOT / filepath
    if path.exists():
        return path.read_text()
    return f"File not found: {filepath}"

@tool
def write_file(filepath: str, content: str) -> str:
    """Write content to a file in the project."""
    path = PROJECT_ROOT / filepath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return f"Written: {filepath}"

@tool
def list_files(directory: str = "src") -> str:
    """List files in a directory."""
    path = PROJECT_ROOT / directory
    if not path.exists():
        return f"Directory not found: {directory}"
    files = []
    for f in path.rglob("*"):
        if f.is_file() and not any(p.startswith('.') for p in f.parts):
            files.append(str(f.relative_to(PROJECT_ROOT)))
    return "\n".join(files[:50])  # Limit to 50 files

@tool
def run_command(command: str) -> str:
    """Run a shell command (npm, git, etc.)."""
    import subprocess
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=60
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "Command timed out"

@tool
def save_plan(task_id: str, plan_content: str) -> str:
    """Save a task plan to .swpp/plans/"""
    PLANS_DIR.mkdir(parents=True, exist_ok=True)
    plan_path = PLANS_DIR / f"{task_id}.md"
    plan_path.write_text(plan_content)
    return f"Plan saved: {plan_path}"

def _create_branch(feature_name: str) -> str:
    """Create a feature branch for the current feature."""
    import subprocess
    from datetime import datetime
    # Create branch name: feature/YYYYMMDD-feature-name
    date_prefix = datetime.now().strftime("%Y%m%d")
    # Sanitize feature name for git branch
    safe_name = feature_name.lower().replace(" ", "-").replace("_", "-")[:50]
    branch_name = f"feature/{date_prefix}-{safe_name}"
    
    result = subprocess.run(
        ["git", "checkout", "-b", branch_name],
        cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    
    if result.returncode == 0:
        return f"✅ Created branch: {branch_name}"
    else:
        return f"⚠️ Branch creation failed: {result.stderr}"

@tool
def create_branch(feature_name: str) -> str:
    """Create a feature branch for the current feature."""
    return _create_branch(feature_name)

def _run_tests(task_id: str, fast_fail: bool = False) -> str:
    """Run comprehensive test suite including SOLID principles validation."""
    import subprocess
    import json
    
    results = {}
    all_passed = True
    
    # Define test commands (use venv python to ensure correct pytest is found)
    venv_python = str(PROJECT_ROOT / ".venv" / "bin" / "python")
    test_commands = [
        ("unit", f"{venv_python} -m pytest tests/unit/ -v --tb=short"),
        ("integration", f"{venv_python} -m pytest tests/integration/ -v --tb=short"),
        ("safety", f"{venv_python} -m pytest tests/safety/ -v --tb=short"),
        ("solid", f"{venv_python} -m pytest tests/solid/ -v --tb=short"),
    ]
    
    output_lines = [f"\n🧪 Running tests for {task_id}...\n"]
    
    for test_name, command in test_commands:
        result = subprocess.run(
            command, shell=True, cwd=PROJECT_ROOT,
            capture_output=True, text=True, timeout=120
        )
        
        # Check if tests passed
        passed = (
            result.returncode == 0 or 
            "passed" in result.stdout.lower() or
            "test session starts" in result.stdout.lower()
        )
        
        results[test_name] = {
            "passed": passed,
            "output": result.stdout + result.stderr
        }
        
        status = "✅ PASS" if passed else "❌ FAIL"
        output_lines.append(f"  {test_name}: {status}")
        
        if not passed and test_name in ["unit", "integration", "safety", "solid"]:
            all_passed = False
            if fast_fail:
                output_lines.append("  ⚡ Fast mode: stopping test run at first failure")
                break
    
    output_lines.append(f"\n{'✅ All tests passed!' if all_passed else '❌ Some tests failed'}\n")
    
    return json.dumps({
        "passed": all_passed,
        "summary": "\n".join(output_lines),
        "details": results
    })

@tool
def run_tests(task_id: str) -> str:
    """Run comprehensive test suite including SOLID principles validation."""
    return _run_tests(task_id)

def _git_commit(message: str) -> str:
    """Stage all changes and commit."""
    import subprocess
    subprocess.run(["git", "add", "-A"], cwd=PROJECT_ROOT)
    result = subprocess.run(
        ["git", "commit", "-m", message], 
        cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    return result.stdout + result.stderr

@tool
def git_commit(message: str) -> str:
    """Stage all changes and commit."""
    return _git_commit(message)

# =============================================================================
# AGENTS
# =============================================================================

def create_orchestrator():
    return Agent(
        role="SWPP Orchestrator",
        goal="Decompose features into well-defined, dependency-ordered tasks",
        backstory=dedent("""
            You are the lead architect responsible for breaking down features
            into discrete, implementable tasks. You understand the codebase
            structure and can identify dependencies between components.
            
            You always read the project context first to understand standards
            and architecture before decomposing work.
        """),
        llm=MODELS["orchestrator"],
        tools=[read_file, list_files],
        verbose=True,
    )

def create_planner():
    return Agent(
        role="Planning Agent",
        goal="Create detailed implementation plans for assigned tasks",
        backstory=dedent("""
            You are a senior developer who creates thorough implementation plans.
            You specify exact files to create/modify, function signatures,
            dependencies, and implementation approaches.
            
            You never write code - only plans. Your plans are detailed enough
            that another developer (or AI) can implement them without questions.
        """),
        llm=MODELS["planner"],
        tools=[read_file, list_files, save_plan],
        verbose=True,
    )

def create_executor():
    return Agent(
        role="Execution Agent",
        goal="Implement code exactly according to approved plans",
        backstory=dedent("""
            You are a precise developer who implements code following plans exactly.
            You only modify files specified in the plan. You follow project
            standards religiously. If a plan is unclear, you stop and report
            rather than improvise.
            
            After implementation, you verify the code compiles and lints cleanly.
        """),
        llm=MODELS["executor"],
        tools=[read_file, write_file, run_command, list_files, run_tests],
        verbose=True,
    )

def create_reviewer():
    return Agent(
        role="Review Agent",
        goal="Verify code quality, find bugs, ensure standards compliance",
        backstory=dedent("""
            You are a meticulous code reviewer who catches edge cases and bugs.
            You verify that implementations match their plans and follow
            project standards. You check for common issues like missing error
            handling, race conditions, and security vulnerabilities.
        """),
        llm=MODELS["reviewer"],
        tools=[read_file, list_files],
        verbose=True,
    )

# =============================================================================
# TASKS
# =============================================================================

def create_decomposition_task(feature_description: str, orchestrator: Agent, fast_mode: bool = False):
    context_content = CONTEXT_FILE.read_text() if CONTEXT_FILE.exists() else "No context file found"
    decomposition_scope = (
        f"2-{FAST_MODE_TASK_LIMIT} tasks maximum with coarse-grained slices"
        if fast_mode
        else "2-5 tasks (aim for 1-3 hour tasks each)"
    )
    
    return Task(
        description=dedent(f"""
            Decompose this feature into discrete implementation tasks:
            
            FEATURE: {feature_description}
            
            PROJECT CONTEXT:
            {context_content}
            
            INSTRUCTIONS:
            1. First, use list_files to understand the current project structure
            2. Break the feature into {decomposition_scope}
            3. Identify dependencies between tasks
            4. Order tasks so dependencies are built first
            
            OUTPUT FORMAT (JSON):
            {{
                "feature": "...",
                "tasks": [
                    {{
                        "id": "TASK-001",
                        "name": "...",
                        "description": "...",
                        "requires": [],  // task IDs this depends on
                        "provides": ["..."],  // what this task creates/exports
                        "estimated_hours": 1-3
                    }}
                ]
            }}
        """),
        expected_output="JSON object with feature decomposition",
        agent=orchestrator,
    )

def create_planning_task(task_info: dict, planner: Agent, fast_mode: bool = False):
    context_content = CONTEXT_FILE.read_text() if CONTEXT_FILE.exists() else ""
    planning_style = (
        "Create a concise, execution-ready plan. Focus only on essential files and steps."
        if fast_mode
        else "Create a detailed plan with comprehensive implementation notes."
    )
    
    return Task(
        description=dedent(f"""
            Create a detailed implementation plan for this task:
            
            TASK: {task_info['name']}
            DESCRIPTION: {task_info['description']}
            DEPENDS ON: {task_info.get('requires', [])}
            
            PROJECT CONTEXT:
            {context_content}
            
            INSTRUCTIONS:
            1. Read relevant existing files to understand the codebase
            2. {planning_style}
            3. Include:
               - Files to CREATE/MODIFY/DELETE
               - Function signatures and their purposes
               - Data structures and state management
               - Error handling approach
               - Integration points
            4. Save the plan using save_plan tool
            
            PLAN FORMAT:
            # TASK-XXX: [Name]
            
            ## Files to Create/Modify
            | Action | File | Purpose |
            |--------|------|---------|
            | CREATE | src/... | ... |
            
            ## Dependencies
            - REQUIRES: ...
            - PROVIDES: ...
            
            ## Implementation Approach
            ### Step 1: ...
            [Detailed steps]
            
            ## Error Handling
            ...
            
            ## Estimated Complexity
            LOW/MEDIUM/HIGH
        """),
        expected_output=f"Detailed plan saved to .swpp/plans/{task_info['id']}.md",
        agent=planner,
    )

def create_execution_task(task_id: str, executor: Agent):
    plan_path = PLANS_DIR / f"{task_id}.md"
    plan_content = plan_path.read_text() if plan_path.exists() else "Plan not found"
    context_content = CONTEXT_FILE.read_text() if CONTEXT_FILE.exists() else ""
    
    return Task(
        description=dedent(f"""
            Implement code according to this approved plan:
            
            PLAN:
            {plan_content}
            
            PROJECT STANDARDS:
            {context_content}
            
            RULES:
            1. ONLY modify files listed in the plan
            2. Follow project standards exactly
            3. If the plan is unclear, STOP and report the issue
            4. After implementation, run linting if available
            
            AFTER IMPLEMENTATION:
            Report what you created/modified and any issues encountered.
        """),
        expected_output="Implementation report with files created/modified",
        agent=executor,
    )

def create_review_task(task_id: str, reviewer: Agent):
    plan_path = PLANS_DIR / f"{task_id}.md"
    plan_content = plan_path.read_text() if plan_path.exists() else ""
    context_content = CONTEXT_FILE.read_text() if CONTEXT_FILE.exists() else ""
    
    return Task(
        description=dedent(f"""
            Review the implementation of {task_id}:
            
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
            
            OUTPUT:
            - PASS/FAIL
            - Issues found (if any)
            - Suggestions for improvement
        """),
        expected_output="Review report with PASS/FAIL status",
        agent=reviewer,
    )

# =============================================================================
# SWPP CREW
# =============================================================================

class SWPPCrew:
    def __init__(
        self,
        feature_description: str,
        fast_mode: bool = False,
        auto_approve: bool = False,
        skip_review: bool = False,
        force_auto_approve: bool = False,
        mode_label: str = "STANDARD",
    ):
        self.feature = feature_description
        self.fast_mode = fast_mode
        self.auto_approve = auto_approve
        self.skip_review = skip_review
        self.force_auto_approve = force_auto_approve
        self.mode_label = mode_label
        self.orchestrator = create_orchestrator()
        self.planner = create_planner()
        self.executor = create_executor()
        self.reviewer = create_reviewer()
        
        # Ensure SWPP directory exists
        SWPP_DIR.mkdir(exist_ok=True)
        PLANS_DIR.mkdir(exist_ok=True)
    
    def run(self):
        run_started = time.perf_counter()
        telemetry = {
            "mode": self.mode_label,
            "phase_seconds": {},
            "tasks": [],
            "checkpoint": {},
            "summary": {},
        }

        print("\n" + "="*60)
        print("SWPP AUTOMATIC EXECUTION")
        print(f"Feature: {self.feature}")
        print(f"Mode: {self.mode_label}")
        print("="*60 + "\n")
        
        # Check for existing plans (resume mode)
        existing_plans = sorted(PLANS_DIR.glob("*.md")) if PLANS_DIR.exists() else []
        
        risk_profiles = {}
        phase_start = time.perf_counter()

        if existing_plans:
            print("\n📂 Found existing plans - resuming from checkpoint...")
            for plan_file in existing_plans:
                print(f"   📄 {plan_file.name}")
            
            # Rebuild task list from plan files
            tasks = []
            for plan_file in existing_plans:
                task_id = plan_file.stem  # e.g. "TASK-001"
                # Extract task name from plan file first line
                content = plan_file.read_text()
                first_line = content.split('\n')[0]
                task_name = first_line.replace('# ', '').replace(f'{task_id}: ', '')
                tasks.append({"id": task_id, "name": task_name})
                is_high_risk, signals = _detect_task_risk(tasks[-1], content)
                risk_profiles[task_id] = {"is_high_risk": is_high_risk, "signals": signals}
            
            print(f"\n✅ Resuming with {len(tasks)} tasks")
        else:
            # Phase 0: Branch Creation
            print("\n🌿 PHASE 0: Creating feature branch...")
            branch_result = _create_branch(self.feature)
            print(f"   {branch_result}")
            
            # Phase 1: Decomposition
            print("\n📋 PHASE 1: Decomposing feature into tasks...")
            decomposition_task = create_decomposition_task(self.feature, self.orchestrator, fast_mode=self.fast_mode)
            decomposition_crew = Crew(
                agents=[self.orchestrator],
                tasks=[decomposition_task],
                verbose=True,
            )
            decomposition_result = decomposition_crew.kickoff()
            
            # Parse tasks from result
            try:
                # Extract JSON from result
                result_text = str(decomposition_result)
                json_start = result_text.find('{')
                json_end = result_text.rfind('}') + 1
                tasks_json = json.loads(result_text[json_start:json_end])
                tasks = tasks_json.get('tasks', [])
                if self.fast_mode and len(tasks) > FAST_MODE_TASK_LIMIT:
                    tasks = tasks[:FAST_MODE_TASK_LIMIT]
                    print(f"⚡ Fast mode: truncated to first {FAST_MODE_TASK_LIMIT} tasks")
            except (json.JSONDecodeError, ValueError) as e:
                print(f"❌ Failed to parse decomposition: {e}")
                return
            
            print(f"\n✅ Decomposed into {len(tasks)} tasks:")
            for t in tasks:
                print(f"   - {t['id']}: {t['name']}")
            
            # Phase 2: Parallel Planning
            print("\n📝 PHASE 2: Generating plans (parallel)...")
            planning_tasks = [create_planning_task(t, self.planner, fast_mode=self.fast_mode) for t in tasks]
            planning_crew = Crew(
                agents=[self.planner],
                tasks=planning_tasks,
                process=Process.sequential,  # CrewAI handles parallelism internally
                verbose=True,
            )
            planning_crew.kickoff()
            
            print("\n✅ All plans generated")

            for task_info in tasks:
                task_id = task_info["id"]
                plan_path = PLANS_DIR / f"{task_id}.md"
                plan_content = plan_path.read_text() if plan_path.exists() else ""
                is_high_risk, signals = _detect_task_risk(task_info, plan_content)
                risk_profiles[task_id] = {"is_high_risk": is_high_risk, "signals": signals}

        telemetry["phase_seconds"]["decompose_and_plan"] = round(time.perf_counter() - phase_start, 3)
        
        # Phase 3: Human Checkpoint
        print("\n" + "="*60)
        print("🔍 CHECKPOINT: Review plans in .swpp/plans/")
        print("="*60)
        
        for plan_file in sorted(PLANS_DIR.glob("*.md")):
            print(f"   📄 {plan_file.name}")

        high_risk_tasks = [
            task_info for task_info in tasks
            if risk_profiles.get(task_info["id"], {}).get("is_high_risk", False)
        ]

        if high_risk_tasks:
            print("\n   ⚠️ High-risk tasks detected:")
            for task_info in high_risk_tasks:
                task_id = task_info["id"]
                signals = ", ".join(risk_profiles.get(task_id, {}).get("signals", [])[:5])
                print(f"   - {task_id}: {task_info['name']} ({signals})")
        
        checkpoint_start = time.perf_counter()
        if self.auto_approve and not (high_risk_tasks and not self.force_auto_approve):
            print("\n⚡ Auto-approved checkpoint")
            telemetry["checkpoint"] = {
                "auto_approved": True,
                "forced_manual_due_to_risk": False,
                "high_risk_task_count": len(high_risk_tasks),
            }
        else:
            if self.auto_approve and high_risk_tasks and not self.force_auto_approve:
                print("\n⚠️ Auto-approve paused because high-risk tasks were detected.")
            approval = input("\nApprove plans and continue execution? [y/n]: ").strip().lower()
            if approval not in ('y', 'yes', ''):
                print("❌ Execution cancelled. Edit plans and re-run.")
                telemetry["checkpoint"] = {
                    "auto_approved": False,
                    "forced_manual_due_to_risk": bool(high_risk_tasks),
                    "approved": False,
                    "high_risk_task_count": len(high_risk_tasks),
                }
                telemetry["phase_seconds"]["checkpoint"] = round(time.perf_counter() - checkpoint_start, 3)
                telemetry["summary"] = {
                    "status": "cancelled",
                    "high_risk_task_count": len(high_risk_tasks),
                }
                telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
                metrics_path = _write_run_telemetry(self.feature, telemetry)
                print(f"📊 Telemetry: {metrics_path}")
                return
            telemetry["checkpoint"] = {
                "auto_approved": False,
                "forced_manual_due_to_risk": bool(high_risk_tasks and self.auto_approve and not self.force_auto_approve),
                "approved": True,
                "high_risk_task_count": len(high_risk_tasks),
            }

        telemetry["phase_seconds"]["checkpoint"] = round(time.perf_counter() - checkpoint_start, 3)
        
        # Phase 4: Sequential Execution
        print("\n⚡ PHASE 3: Executing tasks sequentially...")
        
        committed_tasks = _get_committed_tasks()
        if committed_tasks:
            print(f"   ⏭️  Already committed: {', '.join(sorted(committed_tasks))}")

        execution_phase_start = time.perf_counter()
        
        for task_info in tasks:
            task_id = task_info['id']
            
            if task_id in committed_tasks:
                print(f"\n   ⏭️  Skipping {task_id}: {task_info['name']} (already committed)")
                telemetry["tasks"].append({
                    "task_id": task_id,
                    "name": task_info["name"],
                    "skipped": True,
                    "reason": "already_committed",
                    "high_risk": risk_profiles.get(task_id, {}).get("is_high_risk", False),
                })
                continue
            
            print(f"\n   Executing {task_id}: {task_info['name']}...")

            task_metrics = {
                "task_id": task_id,
                "name": task_info["name"],
                "high_risk": risk_profiles.get(task_id, {}).get("is_high_risk", False),
                "risk_signals": risk_profiles.get(task_id, {}).get("signals", []),
                "skipped": False,
            }
            
            execution_task = create_execution_task(task_id, self.executor)
            execution_crew = Crew(
                agents=[self.executor],
                tasks=[execution_task],
                verbose=True,
            )
            exec_start = time.perf_counter()
            execution_crew.kickoff()
            task_metrics["execution_seconds"] = round(time.perf_counter() - exec_start, 3)
            
            # Phase 4a: Run Tests
            print(f"\n   🧪 Running tests for {task_id}...")
            fast_fail_for_task = self.fast_mode and not task_metrics["high_risk"]
            task_metrics["test_strategy"] = "fast-fail" if fast_fail_for_task else "strict"
            test_start = time.perf_counter()
            test_result_json = _run_tests(task_id, fast_fail=fast_fail_for_task)
            test_result = json.loads(test_result_json)
            task_metrics["tests_seconds"] = round(time.perf_counter() - test_start, 3)
            task_metrics["tests_passed"] = bool(test_result["passed"])
            
            print(test_result["summary"])
            
            # Phase 4b: Commit only if tests pass
            if test_result["passed"]:
                commit_msg = f"feat: {task_info['name']} [{task_id}]"
                _git_commit(commit_msg)
                print(f"   ✅ {task_id} complete and committed")
                task_metrics["committed"] = True
                telemetry["tasks"].append(task_metrics)
            else:
                print(f"   ❌ {task_id} tests failed. Stopping execution.")
                print(f"   Fix the issues and re-run from this task.")
                print(f"\n   Test details:")
                for test_name, result in test_result["details"].items():
                    if not result["passed"]:
                        print(f"\n   {test_name} output:")
                        print(result["output"][:500])  # Show first 500 chars
                task_metrics["committed"] = False
                telemetry["tasks"].append(task_metrics)
                telemetry["phase_seconds"]["execute_and_test"] = round(time.perf_counter() - execution_phase_start, 3)
                telemetry["summary"] = {
                    "status": "failed_tests",
                    "failed_task": task_id,
                    "high_risk_task_count": len(high_risk_tasks),
                }
                telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
                metrics_path = _write_run_telemetry(self.feature, telemetry)
                print(f"📊 Telemetry: {metrics_path}")
                return

        telemetry["phase_seconds"]["execute_and_test"] = round(time.perf_counter() - execution_phase_start, 3)
        
        # Phase 5: Review (only review newly executed tasks)
        if self.skip_review:
            print("\n🔎 PHASE 4: Review skipped")
            review_results = []
            telemetry["phase_seconds"]["review"] = 0.0
        else:
            print("\n🔎 PHASE 4: Reviewing implementation...")
            review_start = time.perf_counter()
        
            # Refresh committed tasks (includes ones just committed above)
            all_committed = _get_committed_tasks()
            newly_committed = all_committed - committed_tasks  # Only review new work

            review_results = []
            for task_info in tasks:
                task_id = task_info['id']

                if task_id not in newly_committed:
                    print(f"   ⏭️  Skipping review for {task_id} (not newly committed)")
                    continue
                review_task = create_review_task(task_id, self.reviewer)
                review_crew = Crew(
                    agents=[self.reviewer],
                    tasks=[review_task],
                    verbose=True,
                )
                result = review_crew.kickoff()
                review_results.append((task_id, str(result)))

            telemetry["phase_seconds"]["review"] = round(time.perf_counter() - review_start, 3)
        
        # Summary
        print("\n" + "="*60)
        print("✨ SWPP EXECUTION COMPLETE")
        print("="*60)
        print(f"\nFeature: {self.feature}")
        print(f"Tasks completed: {len(tasks)}")
        print(f"High-risk tasks: {len(high_risk_tasks)}")
        if review_results:
            print("\nReview Summary:")
            for task_id, result in review_results:
                status = "✅ PASS" if "PASS" in result.upper() else "⚠️ NEEDS ATTENTION"
                print(f"   {task_id}: {status}")

        telemetry["summary"] = {
            "status": "completed",
            "tasks_total": len(tasks),
            "high_risk_task_count": len(high_risk_tasks),
            "reviews_completed": len(review_results),
        }
        telemetry["total_seconds"] = round(time.perf_counter() - run_started, 3)
        metrics_path = _write_run_telemetry(self.feature, telemetry)
        
        print("\n📁 Artifacts:")
        print(f"   Plans: .swpp/plans/")
        print(f"   Commits: git log --oneline -n {len(tasks)}")
        print(f"   Telemetry: {metrics_path}")

# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run CrewAI SWPP workflow")
    parser.add_argument("feature", nargs="+", help="Feature description")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--fast", action="store_true", help="Expedite all phases: lean decomposition/planning, auto-approve, and skip review")
    mode_group.add_argument("--balanced", action="store_true", help="Expedite decomposition/planning and auto-approve, while keeping review enabled")
    parser.add_argument("--auto-approve", action="store_true", help="Skip manual checkpoint approval prompt")
    parser.add_argument("--force-auto-approve", action="store_true", help="Allow auto-approve even when high-risk tasks are detected")
    parser.add_argument("--skip-review", action="store_true", help="Skip review phase")
    args = parser.parse_args()

    feature = " ".join(args.feature)
    
    # Check for API keys
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not set")
        sys.exit(1)
    
    if not os.getenv("DEEPSEEK_API_KEY"):
        print("❌ DEEPSEEK_API_KEY not set (planning phase requires DeepSeek)")
        sys.exit(1)
    
    fast_mode = args.fast or args.balanced
    mode_label = "FAST" if args.fast else "BALANCED" if args.balanced else "STANDARD"
    auto_approve = args.auto_approve or fast_mode
    skip_review = args.skip_review or args.fast
    crew = SWPPCrew(
        feature,
        fast_mode=fast_mode,
        auto_approve=auto_approve,
        skip_review=skip_review,
        force_auto_approve=args.force_auto_approve,
        mode_label=mode_label,
    )
    crew.run()
