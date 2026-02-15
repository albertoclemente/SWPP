# Automatic SWPP Setup Guide

## What You Get

Three implementations of automatic SWPP:

| File | Dependencies | Best For |
|------|--------------|----------|
| `swpp_simple.py` | Just `anthropic` | Quick start, full control |
| `swpp_crew.py` | `crewai` + `langchain` | Learning CrewAI, more features |
| `swpp_speckit.py` | `anthropic` + `specify` CLI + `claude` CLI | Spec-driven planning with SpecKit |

### Which runner should I choose?

| If you want... | Choose | Why |
|---|---|---|
| Fast setup with minimal dependencies | `swpp_simple.py` | Fewer moving parts and easier troubleshooting |
| CrewAI agents/tasks/tooling patterns | `swpp_crew.py` | Better fit for multi-agent orchestration workflows |
| Lowest maintenance for small teams | `swpp_simple.py` | Straightforward script with less framework overhead |
| More extensible orchestration structure | `swpp_crew.py` | Native Crew abstractions for scaling agent behavior |
| Spec-driven planning (SpecKit) + SWPP execution | `swpp_speckit.py` | Best specs & plans via SpecKit, implementation by SWPP agents |
| Highest quality planning artefacts | `swpp_speckit.py` | SpecKit generates user stories, data models, API contracts |

All three follow the same overall flow:
```
You run:  python swpp_simple.py "Add competitor scraping"
or:       python swpp_crew.py "Add competitor scraping"
or:       python swpp_speckit.py "Add competitor scraping"

  swpp_simple / swpp_crew:          swpp_speckit:
  1. Decomposes feature → tasks     1. /speckit.specify → spec.md
  2. Generates plans (parallel)     2. /speckit.plan   → plan.md
  3. [You approve]                  3. /speckit.tasks  → tasks.md
  4. Executes code (sequential)     4. [You approve]
  5. Reviews & commits              5. SWPP agents execute code
                                    6. Reviews & commits
```

---

## Quick Start (5 minutes)

### 1. Install Dependencies

```bash
# For swpp_simple.py (recommended to start)
pip install anthropic

# For swpp_crew.py (if you want CrewAI)
pip install crewai langchain-anthropic langchain-google-genai

# For swpp_speckit.py (SpecKit planning + SWPP execution)
pip install anthropic
# Also install the CLIs:
#   specify: https://github.com/specifyit/specify
#   claude:  https://docs.anthropic.com/en/docs/claude-code
```

### 2. Set API Keys

```bash
# Required
export ANTHROPIC_API_KEY="sk-ant-..."

# Optional (for cheaper planning with Gemini)
export GOOGLE_API_KEY="..."
```

Add to `~/.zshrc` or `~/.bashrc` to persist.

### 3. Initialize Your Project

```bash
cd your-project

# Create SWPP directory
mkdir -p .swpp/plans

# Create context file (IMPORTANT - this tells agents about your project)
cat > .swpp/context.md << 'EOF'
# Project Context

## Overview
- Name: Your Project Name
- Type: React + TypeScript
- Purpose: What it does

## Tech Stack
- Frontend: React 18 + TypeScript + Vite
- Styling: Tailwind CSS
- State: Zustand

## Coding Standards
- Async/await only (no .then chains)
- Named exports (no default exports)
- Components: function declarations

## Project Structure
src/
  components/   # React components
  hooks/        # Custom hooks
  lib/          # Utilities
  types/        # TypeScript types
EOF
```

### 4. Run It

```bash
# Copy the script to your project
cp swpp_simple.py your-project/

# Run
cd your-project
python swpp_simple.py "Add user authentication with login form"
```

### 5. Expedite Modes (`--fast` and `--balanced`)

All three runners support two presets to speed up execution:

```bash
# Fastest end-to-end loop (skips review by default)
python swpp_simple.py --fast "Add user authentication with login form"
python swpp_crew.py --fast "Add user authentication with login form"
python swpp_speckit.py --fast "Add user authentication with login form"

# Faster planning/execution, but keeps review enabled
python swpp_simple.py --balanced "Add user authentication with login form"
python swpp_crew.py --balanced "Add user authentication with login form"
python swpp_speckit.py --balanced "Add user authentication with login form"
```

Behavior summary:

- `--fast`: lean decomposition/planning, auto-approve checkpoint, skip review (can be overridden)
- `--balanced`: lean decomposition/planning, auto-approve checkpoint, review stays enabled
- Both modes still keep execution and test gates in place

Optional overrides in any runner:

```bash
# Keep manual checkpoint prompt even in presets
python swpp_simple.py --balanced --auto-approve "..."

# Explicitly skip review in any mode
python swpp_simple.py --balanced --skip-review "..."
```

### 6. SpecKit Runner (`swpp_speckit.py`)

`swpp_speckit.py` combines **SpecKit** (GitHub Spec Kit) for high-quality planning with **SWPP agents** for implementation. Planning happens through SpecKit's Claude Code slash commands; execution stays with SWPP's AI agents — Claude Code never writes your code.

**Full SpecKit command flow:**

```
/speckit.constitution  →  .specify/memory/constitution.md   (project principles)
  ↓
/speckit.specify       →  specs/<branch>/spec.md            (user stories, acceptance criteria)
  ↓
/speckit.clarify       →  refines spec.md                   (de-risks ambiguity)
  ↓
/speckit.plan          →  specs/<branch>/plan.md            (tech stack, data model, contracts)
  ↓
/speckit.checklist     →  specs/<branch>/checklists/        (quality validation)
  ↓
/speckit.tasks         →  specs/<branch>/tasks.md           (T001…T0XX actionable checklist)
  ↓
/speckit.analyze       →  cross-artifact consistency check  (read-only report)
  ↓
[You approve]
  ↓
SWPP agents execute each task  →  test gate  →  git commit
  ↓
Review phase (optional)
```

> `/speckit.implement` is **skipped** — SWPP agents handle execution instead.

**SpecKit commands summary:**

| Command | Description | Required? |
|---------|-------------|-----------|
| `/speckit.constitution` | Establish project principles and guidelines | Optional (skip with `--skip-constitution`) |
| `/speckit.specify` | Define requirements and user stories | **Required** |
| `/speckit.clarify` | Clarify underspecified areas before planning | Optional (skip with `--skip-clarify`) |
| `/speckit.plan` | Create technical implementation plan | **Required** |
| `/speckit.checklist` | Generate quality checklists for requirements validation | Optional (skip with `--skip-checklist`) |
| `/speckit.tasks` | Generate actionable task list | **Required** |
| `/speckit.analyze` | Cross-artifact consistency analysis | Optional (skip with `--skip-analyze`) |
| `/speckit.implement` | Execute tasks | **Skipped** (SWPP agents instead) |

**Prerequisites:**

```bash
# Verify both CLIs are installed
specify version     # Should print Spec Kit version
claude --version    # Should print Claude Code version
```

**Usage:**

```bash
# Standard mode — runs ALL SpecKit phases (constitution, specify, clarify, plan, checklist, tasks, analyze)
python swpp_speckit.py "Add user authentication with OAuth"

# Fast mode — runs only core phases (specify, plan, tasks), skips optional phases + review
python swpp_speckit.py --fast "Add loading spinner"

# Balanced mode — runs only core phases, keeps review
python swpp_speckit.py --balanced "Add dashboard analytics"

# Skip individual optional phases
python swpp_speckit.py --skip-constitution --skip-clarify "Add search feature"

# Choose executor backend (anthropic by default, or crewai)
python swpp_speckit.py --executor crewai "Add dashboard analytics"
```

**SpecKit artefacts generated:**

| File | Description |
|------|-------------|
| `.specify/memory/constitution.md` | Project governing principles |
| `specs/<branch>/spec.md` | Feature spec with user stories, acceptance scenarios |
| `specs/<branch>/plan.md` | Tech plan with architecture, data model, API contracts |
| `specs/<branch>/checklists/` | Quality validation checklists |
| `specs/<branch>/tasks.md` | Dependency-ordered task checklist (T001, T002, …) |
| `specs/<branch>/research.md` | Technical research and decisions (when needed) |
| `specs/<branch>/data-model.md` | Entity definitions (when data is involved) |
| `specs/<branch>/contracts/` | API specifications (OpenAPI/GraphQL) |

### 7. How to Read Telemetry (`swpp_crew.py` and `swpp_speckit.py`)

`swpp_crew.py` and `swpp_speckit.py` write run metrics to `.swpp/metrics_YYYYMMDD_HHMMSS.json`.

Focus on these fields first:

- `phase_seconds`: where time is spent (e.g. `speckit_planning`, `checkpoint`, `execute_and_test`, `review`)
- `tasks[].high_risk` and `tasks[].risk_signals`: why a task was treated as high-risk
- `tasks[].test_strategy`: `fast-fail` for low-risk fast-mode tasks, `strict` for high-risk tasks
- `summary.status`: `completed`, `failed_tests`, or `cancelled`
- `executor_backend` (speckit only): `anthropic` or `crewai`

Use telemetry to improve workflow:

1. If `decompose_and_plan` dominates, simplify feature scope or reduce task count.
2. If `execute_and_test` dominates, split large tasks or optimize tests.
3. If many runs end in `failed_tests`, tighten planning instructions and risk checks.

---

## What Happens

```
$ python swpp_simple.py "Add competitor website scraping"

============================================================
🚀 SWPP AUTOMATIC EXECUTION
   Feature: Add competitor website scraping
============================================================

📋 PHASE 1: Decomposing feature...
   ✅ Decomposed into 3 tasks:
      • TASK-001: Create scraper service (MEDIUM)
      • TASK-002: Build data parser (LOW)
      • TASK-003: Add storage layer (MEDIUM)

📝 PHASE 2: Generating plans...
   Planning TASK-001...
   ✅ Plan saved: TASK-001.md
   Planning TASK-002...
   ✅ Plan saved: TASK-002.md
   Planning TASK-003...
   ✅ Plan saved: TASK-003.md

============================================================
🔍 CHECKPOINT: Review plans before execution
============================================================

   Plans saved in: .swpp/plans/
   📄 TASK-001.md
   📄 TASK-002.md
   📄 TASK-003.md

   Approve and execute? [y/n]: y

⚡ PHASE 3: Executing tasks...

   Executing TASK-001: Create scraper service...
   ✅ Written: src/services/scraper.ts
   ✅ Written: src/types/scraper.ts
   📝 Committed: feat: Create scraper service [TASK-001]

   Executing TASK-002: Build data parser...
   ✅ Written: src/services/parser.ts
   📝 Committed: feat: Build data parser [TASK-002]

   Executing TASK-003: Add storage layer...
   ✅ Written: src/services/storage.ts
   📝 Committed: feat: Add storage layer [TASK-003]

🔎 PHASE 4: Reviewing implementations...
   Reviewing TASK-001...
   ✅ TASK-001: PASS
   Reviewing TASK-002...
   ✅ TASK-002: PASS
   Reviewing TASK-003...
   ⚠️ TASK-003: NEEDS_ATTENTION

============================================================
✨ SWPP COMPLETE
============================================================

   Feature: Add competitor website scraping
   Tasks: 3
   Passed: 2/3

   📊 Report: report_20260213_193045.md
```

---

## Customization

### Change Models (in the script)

```python
# Budget (default) - ~$20/month
ORCHESTRATOR_MODEL = "claude-sonnet-4-5-20250929"
PLANNER_MODEL = "claude-sonnet-4-5-20250929"
EXECUTOR_MODEL = "claude-sonnet-4-5-20250929"
REVIEWER_MODEL = "claude-sonnet-4-5-20250929"

# Premium - ~$77/month
ORCHESTRATOR_MODEL = "claude-opus-4-5-20251101"
PLANNER_MODEL = "claude-sonnet-4-5-20250929"
EXECUTOR_MODEL = "claude-sonnet-4-5-20250929"
REVIEWER_MODEL = "claude-opus-4-5-20251101"
```

### Skip Phases

```bash
# Just decompose (to see tasks without planning)
python -c "from swpp_simple import phase_decompose; phase_decompose('Your feature')"

# Resume from plans (if you edited them)
# Edit swpp_simple.py to start from phase_execute
```

### Use with Existing Plans

If you manually wrote plans:

```bash
# Put your plans in .swpp/plans/TASK-001.md, TASK-002.md, etc.
# Create .swpp/current_feature.json:
{
  "feature": "Your feature",
  "tasks": [
    {"id": "TASK-001", "name": "...", "description": "...", "files_likely_touched": ["src/..."]}
  ]
}
# Then modify the script to skip to phase_execute
```

---

## Troubleshooting

### "No files extracted from response"

The executor's output didn't follow the expected format. Check:
1. The plan was clear about which files to create
2. The context.md has enough project info

Fix: Edit the plan to be more specific, then re-run.

### "Decomposition failed"

The orchestrator couldn't parse the feature. Try:
1. Be more specific: "Add login page with email/password form" vs "Add auth"
2. Check your context.md has project structure info

### High costs

Check token usage in Anthropic console. Reduce by:
1. Using DeepSeek R1 for execution (modify script)
2. Smaller context in context.md
3. Fewer files in file tree (modify `max_depth`)

---

## Project Structure After Running

```
your-project/
├── .swpp/
│   ├── context.md              # Your project standards
│   ├── current_feature.json    # Last decomposition
│   ├── plans/
│   │   ├── TASK-001.md        # Generated plans (or T001.md from speckit)
│   │   ├── TASK-002.md
│   │   └── TASK-003.md
│   ├── metrics_*.json         # Telemetry (crew/speckit runners)
│   └── report_20260213_*.md   # Execution reports
├── .specify/                   # SpecKit scaffold (swpp_speckit.py only)
│   ├── templates/
│   └── scripts/
├── .claude/commands/           # SpecKit slash commands (swpp_speckit.py only)
├── specs/                      # SpecKit artefacts (swpp_speckit.py only)
│   └── 001-feature-name/
│       ├── spec.md
│       ├── plan.md
│       ├── tasks.md
│       └── research.md
├── src/
│   └── [generated code]
├── swpp_simple.py             # Standalone runner
├── swpp_crew.py               # CrewAI runner
├── swpp_speckit.py            # SpecKit planning + SWPP execution runner
└── package.json
```

---

## Next Steps

1. **Run it on MARCO** - Start with a simple feature like "Add URL input form"
2. **Refine context.md** - Better context = better code
3. **Customize prompts** - Edit the `*_PROMPT` strings for your style
4. **Add to your workflow** - `alias swpp="python ~/scripts/swpp_simple.py"` (or alias `swpps` for `swpp_speckit.py`)

---

## Cost Estimate Per Feature

| Feature Size | Tasks | Est. Tokens | Cost (Sonnet) |
|--------------|-------|-------------|---------------|
| Small (1-2 tasks) | 2 | ~50K | ~$0.50 |
| Medium (3-4 tasks) | 4 | ~150K | ~$1.50 |
| Large (5+ tasks) | 6 | ~300K | ~$3.00 |

Budget for ~$20/month = ~15 medium features per month.
