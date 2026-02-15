# swpp_simple.py
# Standalone Automatic SWPP - No CrewAI required
# Just Anthropic API + basic Python
# Run: python swpp_simple.py "Your feature description"

import os
import sys
import json
import asyncio
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from anthropic import Anthropic

# =============================================================================
# CONFIG
# =============================================================================

client = Anthropic()  # Uses ANTHROPIC_API_KEY env var

# Model selection (hybrid stack for cost efficiency)
ORCHESTRATOR_MODEL = "claude-sonnet-4-5-20250929"
PLANNER_MODEL = "claude-sonnet-4-5-20250929"  
EXECUTOR_MODEL = "claude-sonnet-4-5-20250929"
REVIEWER_MODEL = "claude-sonnet-4-5-20250929"

FAST_MODE_TASK_LIMIT = 3

# For premium stack:
# ORCHESTRATOR_MODEL = "claude-opus-4-5-20251101"
# REVIEWER_MODEL = "claude-opus-4-5-20251101"

PROJECT_ROOT = Path.cwd()
SWPP_DIR = PROJECT_ROOT / ".swpp"
PLANS_DIR = SWPP_DIR / "plans"
CONTEXT_FILE = SWPP_DIR / "context.md"

# =============================================================================
# PROMPTS
# =============================================================================

ORCHESTRATOR_PROMPT = """You are the SWPP Orchestrator. Your job is to decompose a feature into discrete, implementable tasks.

PROJECT CONTEXT:
{context}

CURRENT FILE STRUCTURE:
{file_tree}

FEATURE TO DECOMPOSE:
{feature}

INSTRUCTIONS:
1. Break the feature into 2-5 tasks (each 1-3 hours of work)
2. Identify dependencies between tasks
3. Order tasks so dependencies are built first
4. Each task should be independently testable

OUTPUT FORMAT (JSON only, no other text):
{{
  "feature": "...",
  "tasks": [
    {{
      "id": "TASK-001",
      "name": "Short descriptive name",
      "description": "What this task accomplishes",
      "requires": [],
      "provides": ["ComponentName", "hookName"],
      "files_likely_touched": ["src/path/file.ts"],
      "complexity": "LOW|MEDIUM|HIGH"
    }}
  ]
}}"""

PLANNER_PROMPT = """You are a Planning Agent in the SWPP framework. Create a detailed implementation plan.

PROJECT CONTEXT:
{context}

TASK TO PLAN:
- ID: {task_id}
- Name: {task_name}  
- Description: {task_description}
- Depends on: {requires}
- Should provide: {provides}

EXISTING CODE (relevant files):
{relevant_code}

CREATE A DETAILED PLAN with this exact format:

# {task_id}: {task_name}

## Metadata
- Created: {timestamp}
- Status: DRAFT

## Files to Create/Modify

| Action | File Path | Purpose |
|--------|-----------|---------|
| CREATE | src/... | ... |
| MODIFY | src/... | ... |

## Dependencies
- REQUIRES: {requires}
- PROVIDES: {provides}

## Implementation Approach

### Step 1: [Name]
- What to do
- Function signatures: `functionName(param: Type): ReturnType`
- Key implementation details

### Step 2: [Name]
[Continue for each step]

## Error Handling
- What errors can occur
- How to handle them

## Testing Notes
- What to test
- Edge cases

## Estimated Complexity
{complexity}
"""

EXECUTOR_PROMPT = """You are an Execution Agent in the SWPP framework. Implement code exactly according to the plan.

PROJECT STANDARDS:
{context}

APPROVED PLAN TO IMPLEMENT:
{plan}

EXISTING CODE (for reference):
{relevant_code}

RULES:
1. ONLY create/modify files listed in the plan
2. Follow the implementation approach step by step
3. Match function signatures exactly as specified
4. Follow project standards (naming, patterns, error handling)
5. If something is unclear, note it but make a reasonable choice

OUTPUT FORMAT:
For each file, output:

=== FILE: path/to/file.ts ===
[complete file contents]
=== END FILE ===

After all files, output:
=== EXECUTION REPORT ===
Files created: [list]
Files modified: [list]
Issues encountered: [any problems or deviations from plan]
Ready for commit: YES/NO
=== END REPORT ===
"""

REVIEWER_PROMPT = """You are a Review Agent in the SWPP framework. Verify the implementation quality.

ORIGINAL PLAN:
{plan}

IMPLEMENTED CODE:
{implemented_code}

PROJECT STANDARDS:
{context}

REVIEW CHECKLIST:
1. Does implementation match the plan?
2. Are all files from the plan created/modified?
3. Are project standards followed?
4. Is error handling adequate?
5. Are there obvious bugs or edge cases missed?
6. Is the code clean and maintainable?

OUTPUT FORMAT:
## Review: {task_id}

**Status: PASS / FAIL / NEEDS_ATTENTION**

### Checklist
- [ ] Matches plan: YES/NO
- [ ] Standards followed: YES/NO  
- [ ] Error handling: ADEQUATE/NEEDS_WORK
- [ ] Code quality: GOOD/ACCEPTABLE/POOR

### Issues Found
[List any issues]

### Suggestions
[Any improvements]
"""

# =============================================================================
# HELPERS
# =============================================================================

def get_file_tree(directory: Path = PROJECT_ROOT, max_depth: int = 3) -> str:
    """Get a tree of project files."""
    lines = []
    def walk(path: Path, prefix: str = "", depth: int = 0):
        if depth > max_depth:
            return
        items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        for i, item in enumerate(items):
            if item.name.startswith('.') and item.name != '.swpp':
                continue
            if item.name in ['node_modules', '__pycache__', 'venv', 'dist', 'build']:
                continue
            is_last = i == len(items) - 1
            lines.append(f"{prefix}{'└── ' if is_last else '├── '}{item.name}")
            if item.is_dir():
                walk(item, prefix + ('    ' if is_last else '│   '), depth + 1)
    walk(directory)
    return '\n'.join(lines[:100])  # Limit output

def read_file_safe(path: Path) -> str:
    """Read file content safely."""
    try:
        return path.read_text()
    except Exception:
        return ""

def get_relevant_code(file_patterns: list[str]) -> str:
    """Read files that might be relevant."""
    code_parts = []
    for pattern in file_patterns:
        path = PROJECT_ROOT / pattern
        if path.exists() and path.is_file():
            content = read_file_safe(path)
            if content:
                code_parts.append(f"=== {pattern} ===\n{content}\n")
    return '\n'.join(code_parts) if code_parts else "No existing code found."

def call_claude(system: str, user: str, model: str) -> str:
    """Make an API call to Claude."""
    response = client.messages.create(
        model=model,
        max_tokens=8000,
        system=system,
        messages=[{"role": "user", "content": user}]
    )
    return response.content[0].text

def parse_files_from_response(response: str) -> dict[str, str]:
    """Extract file contents from executor response."""
    files = {}
    current_file = None
    current_content = []
    
    for line in response.split('\n'):
        if line.startswith('=== FILE:'):
            if current_file:
                files[current_file] = '\n'.join(current_content)
            current_file = line.replace('=== FILE:', '').replace('===', '').strip()
            current_content = []
        elif line.strip() == '=== END FILE ===' and current_file:
            files[current_file] = '\n'.join(current_content)
            current_file = None
            current_content = []
        elif current_file:
            current_content.append(line)
    
    return files

def write_files(files: dict[str, str]):
    """Write files to disk."""
    for filepath, content in files.items():
        path = PROJECT_ROOT / filepath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        print(f"   ✅ Written: {filepath}")

def git_commit(message: str):
    """Stage and commit changes."""
    subprocess.run(["git", "add", "-A"], cwd=PROJECT_ROOT, capture_output=True)
    result = subprocess.run(
        ["git", "commit", "-m", message],
        cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"   📝 Committed: {message}")
    else:
        print(f"   ⚠️ Git commit failed: {result.stderr}")

# =============================================================================
# SWPP PHASES
# =============================================================================

def phase_decompose(feature: str, fast_mode: bool = False) -> list[dict]:
    """Phase 1: Decompose feature into tasks."""
    print("\n📋 PHASE 1: Decomposing feature...")
    
    context = read_file_safe(CONTEXT_FILE) or "No context file found."
    file_tree = get_file_tree()
    
    prompt = ORCHESTRATOR_PROMPT.format(
        context=context,
        file_tree=file_tree,
        feature=feature
    )
    if fast_mode:
        prompt += (
            "\n\nFAST MODE INSTRUCTIONS:\n"
            f"- Keep decomposition to 2-{FAST_MODE_TASK_LIMIT} tasks maximum\n"
            "- Prefer larger, coherent slices over many micro-tasks\n"
            "- Keep dependencies linear where possible\n"
        )
    
    response = call_claude(
        system="You are an expert software architect. Output only valid JSON.",
        user=prompt,
        model=ORCHESTRATOR_MODEL
    )
    
    # Parse JSON from response
    try:
        # Find JSON in response
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        result = json.loads(response[json_start:json_end])
        tasks = result.get('tasks', [])
        if fast_mode and len(tasks) > FAST_MODE_TASK_LIMIT:
            tasks = tasks[:FAST_MODE_TASK_LIMIT]
            print(f"   ⚡ Fast mode: truncated to first {FAST_MODE_TASK_LIMIT} tasks")
        
        print(f"   ✅ Decomposed into {len(tasks)} tasks:")
        for t in tasks:
            print(f"      • {t['id']}: {t['name']} ({t.get('complexity', 'MEDIUM')})")
        
        return tasks
    except json.JSONDecodeError as e:
        print(f"   ❌ Failed to parse: {e}")
        print(f"   Raw response: {response[:500]}")
        return []

def phase_plan(tasks: list[dict], fast_mode: bool = False) -> dict[str, str]:
    """Phase 2: Generate plans for all tasks."""
    print("\n📝 PHASE 2: Generating plans...")
    
    context = read_file_safe(CONTEXT_FILE) or ""
    plans = {}
    
    for task in tasks:
        task_id = task['id']
        print(f"   Planning {task_id}...")
        
        relevant_code = get_relevant_code(task.get('files_likely_touched', []))
        
        prompt = PLANNER_PROMPT.format(
            context=context,
            task_id=task_id,
            task_name=task['name'],
            task_description=task['description'],
            requires=task.get('requires', []),
            provides=task.get('provides', []),
            relevant_code=relevant_code,
            timestamp=datetime.now().isoformat(),
            complexity=task.get('complexity', 'MEDIUM')
        )
        if fast_mode:
            prompt += (
                "\n\nFAST MODE INSTRUCTIONS:\n"
                "- Keep plan concise and execution-ready\n"
                "- Limit to essential files and steps only\n"
                "- Avoid optional enhancements\n"
            )
        
        plan = call_claude(
            system="You are a senior developer creating implementation plans.",
            user=prompt,
            model=PLANNER_MODEL
        )
        
        # Save plan
        plan_path = PLANS_DIR / f"{task_id}.md"
        plan_path.write_text(plan)
        plans[task_id] = plan
        print(f"   ✅ Plan saved: {plan_path.name}")
    
    return plans

def phase_execute(tasks: list[dict], plans: dict[str, str]):
    """Phase 3: Execute plans sequentially."""
    print("\n⚡ PHASE 3: Executing tasks...")
    
    context = read_file_safe(CONTEXT_FILE) or ""
    
    for task in tasks:
        task_id = task['id']
        print(f"\n   Executing {task_id}: {task['name']}...")
        
        plan = plans.get(task_id, "")
        relevant_code = get_relevant_code(task.get('files_likely_touched', []))
        
        prompt = EXECUTOR_PROMPT.format(
            context=context,
            plan=plan,
            relevant_code=relevant_code
        )
        
        response = call_claude(
            system="You are a precise developer. Output complete file contents.",
            user=prompt,
            model=EXECUTOR_MODEL
        )
        
        # Parse and write files
        files = parse_files_from_response(response)
        if files:
            write_files(files)
            git_commit(f"feat: {task['name']} [{task_id}]")
        else:
            print(f"   ⚠️ No files extracted from response")
            print(f"   Response preview: {response[:500]}")

def phase_review(tasks: list[dict], plans: dict[str, str]) -> list[tuple[str, str]]:
    """Phase 4: Review all implementations."""
    print("\n🔎 PHASE 4: Reviewing implementations...")
    
    context = read_file_safe(CONTEXT_FILE) or ""
    results = []
    
    for task in tasks:
        task_id = task['id']
        print(f"   Reviewing {task_id}...")
        
        plan = plans.get(task_id, "")
        
        # Read implemented files
        implemented_code = get_relevant_code(task.get('files_likely_touched', []))
        
        prompt = REVIEWER_PROMPT.format(
            plan=plan,
            implemented_code=implemented_code,
            context=context,
            task_id=task_id
        )
        
        review = call_claude(
            system="You are a thorough code reviewer.",
            user=prompt,
            model=REVIEWER_MODEL
        )
        
        # Determine status
        status = "PASS" if "PASS" in review.upper() and "FAIL" not in review.upper() else "NEEDS_ATTENTION"
        results.append((task_id, status, review))
        print(f"   {'✅' if status == 'PASS' else '⚠️'} {task_id}: {status}")
    
    return results

# =============================================================================
# MAIN
# =============================================================================

def run_swpp(
    feature: str,
    fast_mode: bool = False,
    auto_approve: bool = False,
    skip_review: bool = False,
    mode_label: str = "STANDARD",
):
    """Run the complete SWPP workflow."""
    print("\n" + "="*60)
    print("🚀 SWPP AUTOMATIC EXECUTION")
    print(f"   Feature: {feature}")
    print(f"   Mode: {mode_label}")
    print("="*60)
    
    # Ensure directories exist
    SWPP_DIR.mkdir(exist_ok=True)
    PLANS_DIR.mkdir(exist_ok=True)
    
    # Phase 1: Decompose
    tasks = phase_decompose(feature, fast_mode=fast_mode)
    if not tasks:
        print("❌ Decomposition failed. Check the error above.")
        return
    
    # Save decomposition
    decomp_path = SWPP_DIR / "current_feature.json"
    decomp_path.write_text(json.dumps({"feature": feature, "tasks": tasks}, indent=2))
    
    # Phase 2: Plan
    plans = phase_plan(tasks, fast_mode=fast_mode)
    
    # Checkpoint
    print("\n" + "="*60)
    print("🔍 CHECKPOINT: Review plans before execution")
    print("="*60)
    print(f"\n   Plans saved in: {PLANS_DIR}/")
    for f in sorted(PLANS_DIR.glob("*.md")):
        print(f"   📄 {f.name}")
    
    if auto_approve:
        print("\n   ⚡ Auto-approved (fast mode)")
    else:
        approval = input("\n   Approve and execute? [y/n]: ").strip().lower()
        if approval != 'y':
            print("\n   ❌ Cancelled. Edit plans and run again.")
            return
    
    # Phase 3: Execute
    phase_execute(tasks, plans)
    
    # Phase 4: Review
    if skip_review:
        print("\n🔎 PHASE 4: Review skipped")
        results = []
    else:
        results = phase_review(tasks, plans)
    
    # Summary
    print("\n" + "="*60)
    print("✨ SWPP COMPLETE")
    print("="*60)
    print(f"\n   Feature: {feature}")
    print(f"   Tasks: {len(tasks)}")
    if results:
        print(f"   Passed: {sum(1 for _, s, _ in results if s == 'PASS')}/{len(results)}")
    
    if results:
        print("\n   Review Summary:")
        for task_id, status, _ in results:
            print(f"   {'✅' if status == 'PASS' else '⚠️'} {task_id}: {status}")
    
    # Save full report
    report_path = SWPP_DIR / f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    report = f"# SWPP Report: {feature}\n\n"
    report += f"Date: {datetime.now().isoformat()}\n\n"
    report += "## Tasks\n"
    for task in tasks:
        report += f"- {task['id']}: {task['name']}\n"
    report += "\n## Reviews\n"
    if results:
        for task_id, status, review in results:
            report += f"\n### {task_id}: {status}\n{review}\n"
    else:
        report += "\nReview skipped.\n"
    report_path.write_text(report)
    print(f"\n   📊 Report: {report_path.name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run standalone SWPP workflow")
    parser.add_argument("feature", nargs="+", help="Feature description")
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--fast", action="store_true", help="Expedite all phases: lean decomposition/planning, auto-approve, and skip review")
    mode_group.add_argument("--balanced", action="store_true", help="Expedite decomposition/planning and auto-approve, while keeping review enabled")
    parser.add_argument("--auto-approve", action="store_true", help="Skip manual checkpoint approval prompt")
    parser.add_argument("--skip-review", action="store_true", help="Skip review phase")
    args = parser.parse_args()
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ Set ANTHROPIC_API_KEY environment variable")
        sys.exit(1)
    
    feature = " ".join(args.feature)
    fast_mode = args.fast or args.balanced
    mode_label = "FAST" if args.fast else "BALANCED" if args.balanced else "STANDARD"
    auto_approve = args.auto_approve or fast_mode
    skip_review = args.skip_review or args.fast
    run_swpp(
        feature,
        fast_mode=fast_mode,
        auto_approve=auto_approve,
        skip_review=skip_review,
        mode_label=mode_label,
    )
