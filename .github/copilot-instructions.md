# SWPP Framework - AI Agent Instructions

## Overview

SWPP (Service Worker Pattern for Programming) is a multi-agent AI development automation framework that decomposes features into tasks, generates plans, executes implementations, and reviews code quality. It orchestrates multiple AI models (Claude, Gemini) in a structured workflow.

## Architecture Pattern: 4-Agent Flow

```
Feature → [Orchestrator] → Tasks → [Planning Agents] → Plans → [Checkpoint]
             ↓
[Executor Agents] → Code → [Review Agents] → Report + Git Commits
```

1. **Orchestrator** (Claude Opus/Sonnet): Decomposes features into 2-5 discrete tasks with dependencies
2. **Planning Agents** (Claude Sonnet/Gemini): Generate detailed implementation plans (runs in parallel)
3. **Executor Agents** (Claude Sonnet): Implement code following approved plans (runs sequentially)
4. **Review Agents** (Claude Opus/Sonnet): Verify quality, standards compliance, find bugs

## Primary Implementation: CrewAI

[swpp_crew.py](swpp_crew.py) is the primary implementation using `crewai` + `langchain`:
- Agent/Task abstractions with clear role separation
- Built-in parallel planning capabilities
- Tool system via `@tool` decorator
- ~472 lines with structured agent definitions

**CrewAI Agent Pattern:**
```python
agent = Agent(
    role="Clear role name",
    goal="Specific, measurable goal",
    backstory="Context for decision-making",
    llm=MODELS["agent_type"],
    tools=[tool1, tool2],
    verbose=True
)
```

**CrewAI Task Pattern:**
```python
task = Task(
    description="Detailed instructions with context",
    expected_output="Specific format expected",
    agent=assigned_agent
)
```

Alternative: [swpp_simple.py](swpp_simple.py) - standalone version using only `anthropic` package for custom workflows.

SpecKit variant: [swpp_speckit.py](swpp_speckit.py) - uses GitHub Spec Kit (`specify` CLI) for planning and SWPP agents for execution:
- All SpecKit slash commands: `/speckit.constitution`, `/speckit.specify`, `/speckit.clarify`, `/speckit.plan`, `/speckit.checklist`, `/speckit.tasks`, `/speckit.analyze`
- `/speckit.implement` is **skipped** — SWPP AI agents (anthropic or crewai backend) handle execution
- Optional phases (constitution, clarify, checklist, analyze) can be individually skipped via `--skip-*` flags
- In `--fast` mode, only core phases run (specify, plan, tasks)
- SpecKit generates `specs/<branch>/spec.md`, `plan.md`, `tasks.md`, plus optional `research.md`, `data-model.md`, `contracts/`
- Requires `specify` CLI + `claude` CLI for planning phases only

## Critical File Structure

```
.swpp/                       # SWPP workspace (gitignored)
  context.md                 # Project standards, tech stack, conventions
  plans/                     # Generated task plans (TASK-XXX.md or T001.md)
  current_feature.json       # Active decomposition
  metrics_YYYYMMDD_HHMMSS.json # Run telemetry (crew/speckit)
  report_YYYYMMDD_HHMMSS.md  # Execution reports
specs/                       # SpecKit artefacts (swpp_speckit.py only)
  001-feature-name/
    spec.md                  # Feature specification
    plan.md                  # Implementation plan
    tasks.md                 # Actionable task checklist
    research.md              # Technical research (optional)
    data-model.md            # Entity definitions (optional)
    contracts/               # API specs (optional)
```

`.swpp/context.md` is **essential** - agents read this to understand:
- Tech stack and versions
- Coding standards (naming, patterns, structure)
- Project architecture
- File organization conventions

Without it, agents make generic assumptions.

## Model Selection Strategy

Configured at top of each script in `MODELS` dict or `*_MODEL` constants:

```python
# Budget stack (~$20/month)
ORCHESTRATOR_MODEL = "claude-sonnet-4-5-20250929"
PLANNER_MODEL = "claude-sonnet-4-5-20250929"  # or "gemini-2.5-pro" for 75% cost savings
EXECUTOR_MODEL = "claude-sonnet-4-5-20250929"
REVIEWER_MODEL = "claude-sonnet-4-5-20250929"

# Premium stack (~$77/month)
ORCHESTRATOR_MODEL = "claude-opus-4-5-20251101"  # +37.6% reasoning on complex decomposition
REVIEWER_MODEL = "claude-opus-4-5-20251101"      # Better edge case detection
```

**Why hybrid stacks work**: Planning phase runs in parallel (cost multiplier), so Gemini saves 75% there. Execution is sequential and critical, so Sonnet provides consistency.

## Execution Flow

```bash
python swpp_crew.py "Add user authentication with OAuth"
```

1. **Phase 0: Branch Creation** → Create feature branch `feature/YYYYMMDD-feature-name`
2. **Phase 1: Decompose** → Outputs task list with IDs, dependencies, complexity
3. **Phase 2: Plan** → Parallel planning agents create `TASK-001.md`, `TASK-002.md`, etc.
4. **Checkpoint** → Human reviews plans in `.swpp/plans/`, approves or edits
5. **Phase 3: Execute** → Sequential execution, one task at a time
6. **Phase 4: Test** → Run comprehensive test suite (unit + integration + SOLID validation)
7. **Phase 5: Commit** → Git commit only if ALL tests pass with format `feat: {task_name} [TASK-XXX]`
8. **Phase 6: Review** → Parallel review of all implementations, generates report

### Key Workflow Invariants

- **Feature branch isolation** (one branch per feature, merged after complete validation)
- **Tasks execute sequentially** (respects dependencies, enables incremental commits)
- **Plans execute in parallel** (speed + cost optimization)
- **Human checkpoint** between planning and execution (quality gate)
- **Test gate before commit** (NO commits if tests fail)
- **Each task = one commit** with format `feat: {task_name} [TASK-XXX]`

## Agent Prompt Patterns

All agents use structured prompts with:
- **Context injection**: `.swpp/context.md` content
- **Existing code**: Relevant files from `files_likely_touched`
- **Dependency awareness**: `requires` and `provides` arrays
- **Output format specs**: JSON for orchestrator, markdown tables for planners, `=== FILE: ===` blocks for executors

Example executor output format:
```
=== FILE: src/components/Auth.tsx ===
[complete file contents]
=== END FILE ===

=== FILE: src/hooks/useAuth.ts ===
[complete file contents]
=== END FILE ===
```

Parsing happens in `parse_files_from_response()`.

## Development Conventions

### Running SWPP
```bash
# Set API keys
export ANTHROPIC_API_KEY="sk-ant-..."
export GOOGLE_API_KEY="..."  # optional

# Initialize project (first time)
mkdir -p .swpp/plans
# Create .swpp/context.md with project details

# Run automation
python swpp_simple.py "Feature description"
```

### Testing Changes
```bash
# Dry-run decomposition only
python -c "from swpp_simple import phase_decompose; print(phase_decompose('test feature'))"

# Test with small features first
python swpp_simple.py "Add loading spinner to button"
```

### Debugging
- Chesting Requirements

**CRITICAL**: All code must pass comprehensive tests before committing. Tests must validate:

### Test Coverage Requirements
1. **Unit Tests**: Individual function/class behavior
2. **Integration Tests**: Component interactions and data flow
3. **Safety Tests**: Error handling, edge cases, null checks
4. **Code Quality**: Linting, formatting, type safety
5. **SOLID Principles Validation**:
   - **S**ingle Responsibility: One reason to change per class/function
   - **O**pen/Closed: Open for extension, closed for modification
   - **L**iskov Substitution: Subtypes must be substitutable
   - **I**nterface Segregation: No client forced to depend on unused methods
   - **D**ependency Inversion: Depend on abstractions, not concretions
6. **Modularity**: Loose coupling, high cohesion verification

### Test ExecCrewAI Tool
```python
from crewai.tools import tool

@tool
def new_tool(param: str) -> str:
    """Tool description for agent context."""
    # Implementation
    return result

# Add to agent tools list
executor = Agent(..., tools=[read_file, write_file, new_tool])
```

### Adding Test Categories
Create new test directory and add to `run_tests()` validation:
```python
# tests/architectural/test_solid.py
def test_single_responsibility():
    """Verify each class has one reason to change."""
    # Implementation

def test_dependency_inversion():
    """Verify high-level modules don't depend on low-level details."""
    # Implementation
```

### Modifying Execution Flow
Edit `SWPPCrew.run()` in swpp_crew.py:
```python
# Add branch creation before decomposition
subprocess.run(["git", "checkout", "-b", f"feature/{datetime.now():%Y%m%d}-{feature_slug}"])

# Add test gate before commit
test_results = run_tests(task_id)
if test_results["passed"]:

**Why test gates before commits?**  
Prevents broken code from entering version control. Each commit represents a verified, working increment that passes all quality checks (unit, integration, SOLID, safety).
    git_commit(commit_msg)
else:
    print(f"❌ Tests failed. Fix issues before committing.")
    return  # Stop execution
```

### Custom Plan Format
Edit task descriptions in `create_planning_task()`. Executor must parse the new format accordingly
**Test Gate Rule**: `git_commit()` is ONLY called if `run_tests()` returns `passed: true`.

## Tools & Integrations

- **NEVER commit without running tests** - breaks the quality gate
- **NEVER skip test failures** - fix implementation or tests, don't bypass
- Don't write tests after implementation - write alongside or use TDD
- Don't ignore SOLID violations - they accumulate technical debt
### Built-in Too with CrewAI
python swpp_crew.py "Feature description"

# Create feature branch manually
git checkout -b feature/$(date +%Y%m%d)-feature-name

# Run comprehensive test suite
pytest tests/ -v --cov=src --cov-report=html

# Run individual test categories
pytest tests/unit/ -v           # Unit tests
pytest tests/integration/ -v    # Integration tests
pytest tests/safety/ -v         # Safety & edge cases
pytest tests/solid/ -v          # SOLID principles
pylint src/                     # Code quality
mypy src/                       # Type checking

# Check test coverage
pytest tests/ --cov=src --cov-report=term-missing

# View last report
cat .swpp/report_*.md | tail -n 100

# See git commits from last run
git log --oneline -n 10

# Review feature branch changes
git diff main...HEAD*: Agent orchestration framework
- **pytest**: Test framework for validation
### External Dependencies
- **Anthropic API**: Primary LLM provider (required)
- **Google Generative AI**: Optional for cost-optimized planning
- **Git**: Required for commit workflow
- **CrewAI**: Only for swpp_crew.py

## Common Modification Patterns

### Adding a Tool
```python
@tool
def new_tool(param: str) -> str:
    """Tool description for agent context."""
    # Implementation
    return result

# Add to agent tools list
executor = Agent(..., tools=[..., new_tool])
```

### Changing Phase Order
Modify `run_swpp()` in swpp_simple.py or `SWPPCrew.run()` in swpp_crew.py. Phases can be skipped or reordered, but decompose → plan → execute → review is optimal.

### Custom Plan Format
Edit `PLANNER_PROMPT` to change markdown structure. Executor prompt must change accordingly to parse new format.

## Key Design Decisions

**Why sequential execution?**  
Parallel execution causes file conflicts and makes debugging harder. Sequential enables incremental commits and clear failure points.

**Why human checkpoint?**  
Agents can misinterpret requirements. Reviewing plans before execution saves cost and prevents cascading errors.

**Why multiple models?**  
Different tasks need different capabilities. Opus excels at decomposition (reasoning), Sonnet at coding (speed + quality), Gemini at planning (cost).

**Why git commits per task?**  
Enables bisecting failures, reviewing changes incrementally, and rolling back specific tasks without losing all work.

## File-Specific Notes

- [SWPP-Model-Recommendations.md](SWPP-Model-Recommendations.md): Benchmarks and cost analysis (updated Feb 2026)
- [SWPP-Complete-Setup-Guide.md](SWPP-Complete-Setup-Guide.md): End-user setup for VS Code + Continue
- [SWPP-AUTOMATIC-SETUP.md](SWPP-AUTOMATIC-SETUP.md): Quick-start for developers
- [SWPP-Cline-Setup-Guide.md](SWPP-Cline-Setup-Guide.md): Alternative IDE configuration

## Anti-Patterns to Avoid

- Don't skip creating `.swpp/context.md` - agents will make poor assumptions
- Don't run multiple SWPP instances concurrently - they share `.swpp/` state
- Don't edit code manually during execution - breaks agent assumptions
- Don't use extremely long feature descriptions - keep to 1-2 sentences
- Don't override sequential execution for parallel - causes conflicts

## Quick Reference Commands

```bash
# Full execution
python swpp_simple.py "Feature description"

# Check what SWPP would decompose without executing
python -c "from swpp_simple import phase_decompose; phase_decompose('test')"

# Resume from existing plans (edit swpp_simple.py to skip phase_decompose/phase_plan)
# Then run normally

# View last report
cat .swpp/report_*.md | tail -n 100

# See git commits from last run
git log --oneline -n 10
```
