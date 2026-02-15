# Complete SWPP Setup Guide
## VS Code + Continue Extension + Multi-Model Automation

**Version 1.0 | February 2026**

---

## Table of Contents

1. [Overview](#1-overview)
2. [Prerequisites](#2-prerequisites)
3. [Step 1: Install VS Code](#step-1-install-vs-code)
4. [Step 2: Install Continue Extension](#step-2-install-continue-extension)
5. [Step 3: Get API Keys](#step-3-get-api-keys)
6. [Step 4: Configure Continue with Multiple Models](#step-4-configure-continue-with-multiple-models)
7. [Step 5: Install Python Dependencies](#step-5-install-python-dependencies)
8. [Step 6: Set Up Environment Variables](#step-6-set-up-environment-variables)
9. [Step 7: Create Your Project Structure](#step-7-create-your-project-structure)
10. [Step 8: Configure the SWPP Script](#step-8-configure-the-swpp-script)
11. [Daily Workflow](#daily-workflow)
12. [Manual Mode: Using Continue Directly](#manual-mode-using-continue-directly)
13. [Automatic Mode: Using the SWPP Script](#automatic-mode-using-the-swpp-script)
14. [Model Selection Strategy](#model-selection-strategy)
15. [Cost Management](#cost-management)
16. [Troubleshooting](#troubleshooting)
17. [Quick Reference Card](#quick-reference-card)

---

## 1. Overview

### What You're Setting Up

```
┌─────────────────────────────────────────────────────────────────┐
│                         YOUR SETUP                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   VS Code                                                       │
│   ├── Continue Extension (chat with any AI model)              │
│   │   ├── Claude Sonnet 4.5  → Complex coding, execution       │
│   │   ├── Claude Opus 4.5    → Review, architecture            │
│   │   ├── Gemini 2.5 Pro     → Planning (75% cheaper)          │
│   │   └── DeepSeek R1        → Simple tasks (95% cheaper)      │
│   │                                                             │
│   └── Terminal                                                  │
│       ├── swpp_simple.py     → Lightweight orchestration        │
│       └── swpp_crew.py       → CrewAI orchestration             │
│           (both call the right model for each phase)           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Two Ways to Work

| Mode | When to Use | How |
|------|-------------|-----|
| **Manual** | Quick questions, small edits | Chat with Continue, pick model |
| **Automatic** | Building features | Run `python swpp_simple.py "feature"` or `python swpp_crew.py "feature"` or `python swpp_speckit.py "feature"` |

### Which runner should I choose?

| If you want... | Choose | Why |
|---|---|---|
| Fast onboarding and simple debugging | `swpp_simple.py` | Minimal dependencies and direct script flow |
| CrewAI-native architecture and task abstractions | `swpp_crew.py` | Aligns with agent/task orchestration patterns |
| Lightweight day-to-day feature work | `swpp_simple.py` | Less operational overhead |
| Long-term extensibility with agent roles | `swpp_crew.py` | Easier to evolve multi-agent behavior |
| Spec-driven planning (SpecKit) + SWPP execution | `swpp_speckit.py` | Best specs via SpecKit slash commands, execution by SWPP agents |
| Highest quality planning artefacts | `swpp_speckit.py` | Generates user stories, data models, API contracts before coding |

---

## 2. Prerequisites

Before starting, ensure you have:

- [ ] A computer (Mac, Windows, or Linux)
- [ ] Internet connection
- [ ] Credit card for API billing (most have free tiers to start)
- [ ] Basic familiarity with terminal/command line

### Time Required

| Step | Time |
|------|------|
| Install VS Code | 5 min |
| Install Continue | 2 min |
| Get API keys | 15 min |
| Configure everything | 20 min |
| **Total** | **~45 minutes** |

---

## Step 1: Install VS Code

### macOS

```bash
# Option A: Download from website
# Go to https://code.visualstudio.com/download
# Download the Mac version
# Drag to Applications folder

# Option B: Using Homebrew
brew install --cask visual-studio-code
```

### Windows

1. Go to https://code.visualstudio.com/download
2. Download the Windows installer
3. Run the installer, accept defaults
4. Check "Add to PATH" when prompted

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install software-properties-common apt-transport-https wget
wget -q https://packages.microsoft.com/keys/microsoft.asc -O- | sudo apt-key add -
sudo add-apt-repository "deb [arch=amd64] https://packages.microsoft.com/repos/vscode stable main"
sudo apt install code
```

### Verify Installation

Open a terminal and type:

```bash
code --version
```

You should see a version number like `1.85.0`.

---

## Step 2: Install Continue Extension

### Method 1: From VS Code (Recommended)

1. Open VS Code
2. Press `Cmd+Shift+X` (Mac) or `Ctrl+Shift+X` (Windows/Linux)
3. Search for "Continue"
4. Find "Continue - Codestral, Claude, and more" by Continue.dev
5. Click **Install**

### Method 2: From Command Line

```bash
code --install-extension continue.continue
```

### Verify Installation

1. Open VS Code
2. Look for the Continue icon in the left sidebar (looks like a play button)
3. Or press `Cmd+L` (Mac) / `Ctrl+L` (Windows) to open Continue chat

You should see a chat panel open.

---

## Step 3: Get API Keys

You need API keys for each model provider. Here's how to get them:

### 3.1 Anthropic (Claude) — Required

1. Go to https://console.anthropic.com
2. Sign up or log in
3. Click **API Keys** in the sidebar
4. Click **Create Key**
5. Name it "SWPP" and copy the key

```
Your key looks like: sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Billing:** Add a payment method under Billing. Claude charges per token:
- Sonnet 4.5: $3 input / $15 output per million tokens
- Opus 4.5: $5 input / $25 output per million tokens

### 3.2 Google (Gemini) — Recommended for Cost Savings

1. Go to https://aistudio.google.com/apikey
2. Sign in with Google account
3. Click **Create API Key**
4. Select a project (or create new)
5. Copy the key

```
Your key looks like: AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

**Billing:** Gemini has a generous free tier. Paid tier is very cheap:
- Gemini 2.5 Pro: ~$1.25 input / $5 output per million tokens

### 3.3 DeepSeek — Optional (For Maximum Savings)

1. Go to https://platform.deepseek.com
2. Sign up with email
3. Go to API Keys section
4. Create a new key
5. Copy it

```
Your key looks like: sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Billing:** DeepSeek is extremely cheap:
- DeepSeek R1: $0.14 input / $0.55 output per million tokens
- Often has free credits for new users

### Store Your Keys Safely

Create a secure note or use a password manager. You'll need these keys in the next steps.

**⚠️ Never share your API keys or commit them to git.**

---

## Step 4: Configure Continue with Multiple Models

### 4.1 Open Continue Settings

1. Open VS Code
2. Press `Cmd+L` (Mac) / `Ctrl+L` (Windows) to open Continue
3. Click the gear icon (⚙️) in the Continue panel
4. Or press `Cmd+Shift+P` → type "Continue: Open Config"

This opens `~/.continue/config.json`

### 4.2 Replace Config File Contents

Delete everything in the file and paste this:

```json
{
  "models": [
    {
      "title": "Claude Sonnet 4.5",
      "provider": "anthropic",
      "model": "claude-sonnet-4-5-20250929",
      "apiKey": "YOUR_ANTHROPIC_API_KEY_HERE"
    },
    {
      "title": "Claude Opus 4.5",
      "provider": "anthropic", 
      "model": "claude-opus-4-5-20251101",
      "apiKey": "YOUR_ANTHROPIC_API_KEY_HERE"
    },
    {
      "title": "Gemini 2.5 Pro",
      "provider": "google",
      "model": "gemini-2.5-pro-preview-05-06",
      "apiKey": "YOUR_GOOGLE_API_KEY_HERE"
    },
    {
      "title": "DeepSeek R1",
      "provider": "openai-compatible",
      "model": "deepseek-reasoner",
      "apiBase": "https://api.deepseek.com/v1",
      "apiKey": "YOUR_DEEPSEEK_API_KEY_HERE"
    }
  ],
  "tabAutocompleteModel": {
    "title": "Claude Sonnet 4.5",
    "provider": "anthropic",
    "model": "claude-sonnet-4-5-20250929",
    "apiKey": "YOUR_ANTHROPIC_API_KEY_HERE"
  },
  "customCommands": [
    {
      "name": "plan",
      "description": "Create an SWPP implementation plan",
      "prompt": "Read .swpp/context.md first. Then create a detailed implementation plan for the following task. Include: files to create/modify, function signatures, implementation steps, error handling approach. Save the plan to .swpp/plans/. Task: {{{ input }}}"
    },
    {
      "name": "execute",
      "description": "Execute an SWPP plan",
      "prompt": "Read .swpp/context.md for project standards. Then read the plan in .swpp/plans/{{{ input }}}. Implement the code exactly as specified in the plan. Only modify files listed in the plan."
    },
    {
      "name": "review",
      "description": "Review code for bugs and issues",
      "prompt": "Review the following code for bugs, edge cases, and adherence to project standards in .swpp/context.md. Be thorough and check for: error handling, security issues, performance problems, and code quality. Code to review: {{{ input }}}"
    }
  ],
  "contextProviders": [
    { "name": "code" },
    { "name": "docs" },
    { "name": "diff" },
    { "name": "terminal" },
    { "name": "problems" },
    { "name": "folder" }
  ],
  "slashCommands": [
    { "name": "edit", "description": "Edit selected code" },
    { "name": "comment", "description": "Add comments to code" },
    { "name": "share", "description": "Share code to pastebin" }
  ]
}
```

### 4.3 Replace Placeholder API Keys

Replace each `YOUR_..._API_KEY_HERE` with your actual keys:

```json
"apiKey": "sk-ant-api03-your-real-key-here"
```

### 4.4 Save and Reload

1. Save the file (`Cmd+S`)
2. Close and reopen VS Code
3. Open Continue (`Cmd+L`)
4. You should see a model dropdown with all your models

### 4.5 Verify Models Work

1. Open Continue chat (`Cmd+L`)
2. Click the model dropdown (shows current model name)
3. Select "Gemini 2.5 Pro"
4. Type: "Say hello and confirm you are Gemini"
5. If it responds, that model works
6. Repeat for each model

---

## Step 5: Install Python Dependencies

### 5.1 Check Python Version

```bash
python3 --version
```

You need Python 3.9 or higher. If not installed:

**macOS:**
```bash
brew install python
```

**Windows:**
Download from https://www.python.org/downloads/

**Linux:**
```bash
sudo apt install python3 python3-pip
```

### 5.2 Install Required Packages

```bash
pip3 install anthropic google-generativeai openai
```

This installs:
- `anthropic` — Claude API client
- `google-generativeai` — Gemini API client  
- `openai` — Used for DeepSeek (OpenAI-compatible API)

### 5.3 Verify Installation

```bash
python3 -c "import anthropic; print('Anthropic OK')"
python3 -c "import google.generativeai; print('Google OK')"
python3 -c "import openai; print('OpenAI OK')"
```

Each should print "OK" without errors.

---

## Step 6: Set Up Environment Variables

Environment variables keep your API keys secure and accessible to scripts.

### macOS / Linux

Edit your shell profile:

```bash
# For Zsh (default on modern Mac)
nano ~/.zshrc

# For Bash
nano ~/.bashrc
```

Add these lines at the end:

```bash
# SWPP API Keys
export ANTHROPIC_API_KEY="sk-ant-api03-your-key-here"
export GOOGLE_API_KEY="AIzaSy-your-key-here"
export DEEPSEEK_API_KEY="sk-your-deepseek-key-here"
```

Save and reload:

```bash
source ~/.zshrc  # or ~/.bashrc
```

### Windows (PowerShell)

```powershell
# Temporary (current session)
$env:ANTHROPIC_API_KEY = "sk-ant-api03-your-key-here"
$env:GOOGLE_API_KEY = "AIzaSy-your-key-here"
$env:DEEPSEEK_API_KEY = "sk-your-deepseek-key-here"

# Permanent (run as administrator)
[System.Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "sk-ant-api03-your-key-here", "User")
[System.Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "AIzaSy-your-key-here", "User")
[System.Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "sk-your-deepseek-key-here", "User")
```

### Verify Environment Variables

```bash
echo $ANTHROPIC_API_KEY
# Should print your key (or first few characters)
```

---

## Step 7: Create Your Project Structure

### 7.1 Create Project Folder

```bash
# Create MARCO project (or your project name)
mkdir -p ~/projects/marco
cd ~/projects/marco

# Initialize git
git init

# Create folder structure
mkdir -p src/{agents,components,lib,types}
mkdir -p .swpp/plans

# Initialize npm (for a TypeScript/React project)
npm init -y
```

### 7.2 Create the SWPP Context File

This is the most important file — it tells AI agents about your project.

```bash
cat > .swpp/context.md << 'EOF'
# MARCO Project Context

## Overview
- **Name:** MARCO (Marketing Analysis & Rival Competitive Overview)
- **Type:** Multi-agent AI application for competitor intelligence
- **Purpose:** Automated competitor analysis for digital marketing agencies

## Tech Stack
- **Frontend:** React 18 + TypeScript 5 + Vite
- **Styling:** Tailwind CSS
- **State Management:** Zustand
- **AI Framework:** Custom orchestration with Claude API
- **Backend:** Node.js + Express (future)
- **Database:** SQLite (MVP) → PostgreSQL (production)

## Project Structure
```
src/
  agents/         # AI agent definitions and orchestration
    prompts/      # Agent prompt templates
  components/     # React UI components
    ui/           # Reusable UI primitives
    features/     # Feature-specific components
  hooks/          # Custom React hooks
  lib/            # Utilities, API clients, helpers
  types/          # TypeScript type definitions
  services/       # Business logic and API calls
```

## Architecture Patterns

### API Response Format
All API functions return:
```typescript
type ApiResponse<T> = {
  success: boolean;
  data?: T;
  error?: string;
}
```

### Error Handling
- Use typed error classes: `ScrapingError`, `AnalysisError`, `ApiError`
- All async operations wrapped in try-catch
- Errors logged with context before re-throwing

### Agent Architecture
- Orchestrator coordinates specialized agents
- Each agent has: name, role, prompt template, tools
- Agents communicate via structured JSON messages

## Coding Standards

### TypeScript
- Strict mode enabled
- No `any` types (use `unknown` if needed)
- Explicit return types on functions
- Interfaces for object shapes, types for unions/primitives

### React
- Function declarations for components (not arrow functions)
- Named exports only (no default exports)
- Props interface named `{ComponentName}Props`
- Custom hooks prefixed with `use`

### Naming Conventions
- Files: `kebab-case.ts` or `kebab-case.tsx`
- Components: `PascalCase`
- Functions/variables: `camelCase`
- Constants: `SCREAMING_SNAKE_CASE`
- Types/Interfaces: `PascalCase`

### Async Code
- Always use `async/await` (never `.then()` chains)
- Handle errors at the appropriate level
- Use `Promise.all()` for parallel operations

### Imports
- Group imports: external → internal → types → styles
- Use absolute imports from `src/` (configured in tsconfig)

## Current State
- [ ] Project initialized
- [ ] Basic folder structure created
- [ ] Building MVP: website analysis only

## What's Next
- WebScraperAgent: Extract data from competitor URLs
- ContentAnalyzer: Analyze messaging and positioning
- ReportGenerator: Create client-ready reports
EOF
```

### 7.3 Create a Sample Plan Template

```bash
cat > .swpp/plans/TEMPLATE.md << 'EOF'
# TASK-XXX: [Task Name]

## Metadata
- Created: [Date]
- Agent: [Planning Agent]
- Status: DRAFT | APPROVED | EXECUTING | COMPLETE

## Files to Create/Modify

| Action | File Path | Purpose |
|--------|-----------|---------|
| CREATE | src/... | Description |
| MODIFY | src/... | Description |

## Dependencies

### Requires (from other tasks)
- None (foundation task)
- OR: TASK-XXX — needs [component/function]

### Provides (to other tasks)
- [ComponentName]: Description
- [functionName]: Description

## Implementation Approach

### Step 1: [Name]
- What to do
- Function signature: `functionName(param: Type): ReturnType`
- Key details

### Step 2: [Name]
- Details...

## Error Handling
- What errors can occur
- How to handle them

## Testing Notes
- What to test
- Edge cases to consider

## Estimated Complexity
LOW | MEDIUM | HIGH (1-3 hours)
EOF
```

### 7.4 Create .gitignore

```bash
cat > .gitignore << 'EOF'
# Dependencies
node_modules/
venv/
__pycache__/

# Build outputs
dist/
build/

# Environment
.env
.env.local
*.log

# IDE
.vscode/settings.json
.idea/

# OS
.DS_Store
Thumbs.db

# SWPP (keep plans, ignore reports)
.swpp/reports/
EOF
```

### 7.5 Open Project in VS Code

```bash
code ~/projects/marco
```

---

## Step 8: Configure the SWPP Script

### 8.1 Create the Multi-Model SWPP Script

Create a new file `swpp_simple.py` in your project root:

```bash
touch ~/projects/marco/swpp_simple.py
```

Open it in VS Code and paste the following content:

```python
#!/usr/bin/env python3
"""
SWPP Automatic Orchestrator
Multi-model support: Claude, Gemini, DeepSeek

Usage: python swpp_simple.py "Your feature description"
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime
from textwrap import dedent

# =============================================================================
# API CLIENTS
# =============================================================================

def get_anthropic_client():
    """Get Anthropic client for Claude models."""
    from anthropic import Anthropic
    return Anthropic()  # Uses ANTHROPIC_API_KEY env var

def get_google_client():
    """Get Google client for Gemini models."""
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    return genai

def get_deepseek_client():
    """Get OpenAI-compatible client for DeepSeek."""
    from openai import OpenAI
    return OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com/v1"
    )

# =============================================================================
# MODEL CONFIGURATION
# =============================================================================

# Which model to use for each SWPP phase
# Adjust based on your budget and quality needs

MODEL_CONFIG = {
    "orchestrator": {
        "provider": "anthropic",
        "model": "claude-sonnet-4-5-20250929",
        # For complex projects, use: "claude-opus-4-5-20251101"
    },
    "planner": {
        "provider": "google",  # Cheaper alternative
        "model": "gemini-2.5-pro-preview-05-06",
        # For better quality, use: "anthropic" + "claude-sonnet-4-5-20250929"
    },
    "executor": {
        "provider": "anthropic",
        "model": "claude-sonnet-4-5-20250929",
        # For simple tasks, use: "deepseek" + "deepseek-reasoner"
    },
    "reviewer": {
        "provider": "anthropic",
        "model": "claude-sonnet-4-5-20250929",
        # For production, use: "claude-opus-4-5-20251101"
    },
}

# =============================================================================
# PATHS
# =============================================================================

PROJECT_ROOT = Path.cwd()
SWPP_DIR = PROJECT_ROOT / ".swpp"
PLANS_DIR = SWPP_DIR / "plans"
CONTEXT_FILE = SWPP_DIR / "context.md"

# =============================================================================
# UNIFIED API CALL
# =============================================================================

def call_model(role: str, system_prompt: str, user_prompt: str) -> str:
    """
    Call the appropriate model based on configuration.
    
    Args:
        role: One of "orchestrator", "planner", "executor", "reviewer"
        system_prompt: System/instruction prompt
        user_prompt: User message
    
    Returns:
        Model response text
    """
    config = MODEL_CONFIG[role]
    provider = config["provider"]
    model = config["model"]
    
    print(f"   📡 Calling {provider}/{model}...")
    
    if provider == "anthropic":
        client = get_anthropic_client()
        response = client.messages.create(
            model=model,
            max_tokens=8000,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}]
        )
        return response.content[0].text
    
    elif provider == "google":
        genai = get_google_client()
        model_instance = genai.GenerativeModel(
            model,
            system_instruction=system_prompt
        )
        response = model_instance.generate_content(user_prompt)
        return response.text
    
    elif provider == "deepseek":
        client = get_deepseek_client()
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=8000
        )
        return response.choices[0].message.content
    
    else:
        raise ValueError(f"Unknown provider: {provider}")

# =============================================================================
# PROMPTS
# =============================================================================

ORCHESTRATOR_SYSTEM = "You are an expert software architect. Output only valid JSON."

ORCHESTRATOR_PROMPT = """Decompose this feature into discrete, implementable tasks.

PROJECT CONTEXT:
{context}

CURRENT FILES:
{file_tree}

FEATURE: {feature}

RULES:
1. Create 2-5 tasks (each 1-3 hours of work)
2. Identify dependencies between tasks
3. Order so dependencies are built first

OUTPUT FORMAT (JSON only):
{{
  "feature": "...",
  "tasks": [
    {{
      "id": "TASK-001",
      "name": "Short name",
      "description": "What this accomplishes",
      "requires": [],
      "provides": ["ExportedThing"],
      "files_likely_touched": ["src/path/file.ts"],
      "complexity": "LOW|MEDIUM|HIGH"
    }}
  ]
}}"""

PLANNER_SYSTEM = "You are a senior developer creating detailed implementation plans."

PLANNER_PROMPT = """Create an implementation plan for this task.

PROJECT CONTEXT:
{context}

TASK:
- ID: {task_id}
- Name: {task_name}
- Description: {task_description}
- Depends on: {requires}
- Should provide: {provides}

EXISTING CODE:
{relevant_code}

OUTPUT FORMAT:
# {task_id}: {task_name}

## Files to Create/Modify
| Action | File Path | Purpose |
|--------|-----------|---------|
| CREATE/MODIFY | src/... | ... |

## Dependencies
- REQUIRES: {requires}
- PROVIDES: {provides}

## Implementation Approach
### Step 1: [Name]
- What to do
- Function signatures
- Key details

[Continue for each step...]

## Error Handling
- Errors and how to handle them

## Estimated Complexity
{complexity}"""

EXECUTOR_SYSTEM = "You are a precise developer. Follow the plan exactly. Output complete file contents."

EXECUTOR_PROMPT = """Implement code according to this plan.

PROJECT STANDARDS:
{context}

PLAN:
{plan}

RULES:
1. ONLY create/modify files listed in the plan
2. Follow standards exactly
3. Include proper error handling
4. Add helpful comments

OUTPUT FORMAT:
For each file:

=== FILE: path/to/file.ts ===
[complete file contents]
=== END FILE ===

After all files:
=== EXECUTION REPORT ===
Files created: [list]
Files modified: [list]
Issues: [any problems]
Ready: YES/NO
=== END REPORT ==="""

REVIEWER_SYSTEM = "You are a thorough code reviewer. Find bugs and issues."

REVIEWER_PROMPT = """Review this implementation.

PLAN:
{plan}

IMPLEMENTED CODE:
{code}

STANDARDS:
{context}

CHECK:
1. Does code match plan?
2. Are standards followed?
3. Is error handling adequate?
4. Any bugs or edge cases?

OUTPUT:
## Review: {task_id}

**Status: PASS / FAIL / NEEDS_ATTENTION**

### Issues Found
[List issues or "None"]

### Suggestions
[Improvements]"""

# =============================================================================
# HELPERS
# =============================================================================

def get_file_tree(max_depth: int = 3) -> str:
    """Get project file tree."""
    lines = []
    def walk(path: Path, prefix: str = "", depth: int = 0):
        if depth > max_depth:
            return
        try:
            items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        except PermissionError:
            return
        for i, item in enumerate(items):
            if item.name.startswith('.') and item.name != '.swpp':
                continue
            if item.name in ['node_modules', '__pycache__', 'venv', 'dist', 'build']:
                continue
            is_last = i == len(items) - 1
            lines.append(f"{prefix}{'└── ' if is_last else '├── '}{item.name}")
            if item.is_dir():
                walk(item, prefix + ('    ' if is_last else '│   '), depth + 1)
    walk(PROJECT_ROOT)
    return '\n'.join(lines[:100])

def read_file(path: Path) -> str:
    """Safely read a file."""
    try:
        return path.read_text()
    except:
        return ""

def get_relevant_code(files: list) -> str:
    """Read specified files."""
    parts = []
    for f in files:
        path = PROJECT_ROOT / f
        if path.exists():
            content = read_file(path)
            if content:
                parts.append(f"=== {f} ===\n{content}")
    return '\n\n'.join(parts) if parts else "No existing code."

def parse_files(response: str) -> dict:
    """Extract files from executor response."""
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

def write_files(files: dict):
    """Write files to disk."""
    for filepath, content in files.items():
        path = PROJECT_ROOT / filepath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        print(f"   ✅ Written: {filepath}")

def git_commit(message: str):
    """Commit changes."""
    subprocess.run(["git", "add", "-A"], cwd=PROJECT_ROOT, capture_output=True)
    result = subprocess.run(
        ["git", "commit", "-m", message],
        cwd=PROJECT_ROOT, capture_output=True, text=True
    )
    if result.returncode == 0:
        print(f"   📝 Committed: {message}")

# =============================================================================
# SWPP PHASES
# =============================================================================

def phase_decompose(feature: str) -> list:
    """Phase 1: Decompose feature into tasks."""
    print("\n" + "="*60)
    print("📋 PHASE 1: DECOMPOSE")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or "No context file."
    file_tree = get_file_tree()
    
    prompt = ORCHESTRATOR_PROMPT.format(
        context=context,
        file_tree=file_tree,
        feature=feature
    )
    
    response = call_model("orchestrator", ORCHESTRATOR_SYSTEM, prompt)
    
    try:
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        result = json.loads(response[json_start:json_end])
        tasks = result.get('tasks', [])
        
        print(f"\n   ✅ Created {len(tasks)} tasks:")
        for t in tasks:
            deps = f" (needs {t['requires']})" if t.get('requires') else ""
            print(f"      • {t['id']}: {t['name']}{deps}")
        
        return tasks
    except json.JSONDecodeError as e:
        print(f"   ❌ Failed to parse: {e}")
        return []

def phase_plan(tasks: list) -> dict:
    """Phase 2: Generate plans."""
    print("\n" + "="*60)
    print("📝 PHASE 2: PLAN")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or ""
    plans = {}
    
    for task in tasks:
        task_id = task['id']
        print(f"\n   Planning {task_id}: {task['name']}...")
        
        relevant_code = get_relevant_code(task.get('files_likely_touched', []))
        
        prompt = PLANNER_PROMPT.format(
            context=context,
            task_id=task_id,
            task_name=task['name'],
            task_description=task['description'],
            requires=task.get('requires', []),
            provides=task.get('provides', []),
            relevant_code=relevant_code,
            complexity=task.get('complexity', 'MEDIUM')
        )
        
        plan = call_model("planner", PLANNER_SYSTEM, prompt)
        
        plan_path = PLANS_DIR / f"{task_id}.md"
        plan_path.write_text(plan)
        plans[task_id] = plan
        print(f"   ✅ Saved: {plan_path.name}")
    
    return plans

def phase_execute(tasks: list, plans: dict):
    """Phase 3: Execute plans."""
    print("\n" + "="*60)
    print("⚡ PHASE 3: EXECUTE")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or ""
    
    for task in tasks:
        task_id = task['id']
        print(f"\n   Executing {task_id}: {task['name']}...")
        
        plan = plans.get(task_id, "")
        
        prompt = EXECUTOR_PROMPT.format(
            context=context,
            plan=plan
        )
        
        response = call_model("executor", EXECUTOR_SYSTEM, prompt)
        
        files = parse_files(response)
        if files:
            write_files(files)
            git_commit(f"feat: {task['name']} [{task_id}]")
        else:
            print(f"   ⚠️ No files extracted")

def phase_review(tasks: list, plans: dict) -> list:
    """Phase 4: Review implementations."""
    print("\n" + "="*60)
    print("🔎 PHASE 4: REVIEW")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or ""
    results = []
    
    for task in tasks:
        task_id = task['id']
        print(f"\n   Reviewing {task_id}...")
        
        plan = plans.get(task_id, "")
        code = get_relevant_code(task.get('files_likely_touched', []))
        
        prompt = REVIEWER_PROMPT.format(
            plan=plan,
            code=code,
            context=context,
            task_id=task_id
        )
        
        review = call_model("reviewer", REVIEWER_SYSTEM, prompt)
        
        status = "PASS" if "PASS" in review.upper() and "FAIL" not in review.upper() else "NEEDS_ATTENTION"
        results.append((task_id, status, review))
        
        icon = "✅" if status == "PASS" else "⚠️"
        print(f"   {icon} {task_id}: {status}")
    
    return results

# =============================================================================
# MAIN
# =============================================================================

def run(feature: str):
    """Run complete SWPP workflow."""
    print("\n" + "="*60)
    print("🚀 SWPP AUTOMATIC EXECUTION")
    print(f"   Feature: {feature}")
    print("   Models:")
    for role, cfg in MODEL_CONFIG.items():
        print(f"      {role}: {cfg['provider']}/{cfg['model']}")
    print("="*60)
    
    # Setup
    SWPP_DIR.mkdir(exist_ok=True)
    PLANS_DIR.mkdir(exist_ok=True)
    
    # Phase 1
    tasks = phase_decompose(feature)
    if not tasks:
        print("❌ Decomposition failed")
        return
    
    # Save decomposition
    (SWPP_DIR / "current.json").write_text(
        json.dumps({"feature": feature, "tasks": tasks}, indent=2)
    )
    
    # Phase 2
    plans = phase_plan(tasks)
    
    # Checkpoint
    print("\n" + "="*60)
    print("🛑 CHECKPOINT: Review plans in .swpp/plans/")
    print("="*60)
    for f in sorted(PLANS_DIR.glob("TASK-*.md")):
        print(f"   📄 {f.name}")
    
    approval = input("\n   Approve and execute? [y/n]: ").strip().lower()
    if approval != 'y':
        print("\n   Cancelled. Edit plans and run again.")
        return
    
    # Phase 3
    phase_execute(tasks, plans)
    
    # Phase 4
    results = phase_review(tasks, plans)
    
    # Summary
    print("\n" + "="*60)
    print("✨ COMPLETE")
    print("="*60)
    passed = sum(1 for _, s, _ in results if s == "PASS")
    print(f"   Tasks: {len(tasks)} | Passed: {passed}/{len(results)}")
    
    for task_id, status, _ in results:
        icon = "✅" if status == "PASS" else "⚠️"
        print(f"   {icon} {task_id}: {status}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python swpp_simple.py \"Feature description\"")
        print("Example: python swpp_simple.py \"Add login page with email and password\"")
        sys.exit(1)
    
    # Check API keys
    missing = []
    if not os.getenv("ANTHROPIC_API_KEY"):
        missing.append("ANTHROPIC_API_KEY")
    if MODEL_CONFIG["planner"]["provider"] == "google" and not os.getenv("GOOGLE_API_KEY"):
        missing.append("GOOGLE_API_KEY")
    if any(c["provider"] == "deepseek" for c in MODEL_CONFIG.values()) and not os.getenv("DEEPSEEK_API_KEY"):
        missing.append("DEEPSEEK_API_KEY")
    
    if missing:
        print(f"❌ Missing environment variables: {', '.join(missing)}")
        sys.exit(1)
    
    run(" ".join(sys.argv[1:]))
```

### 8.2 Make Script Executable (Mac/Linux)

```bash
chmod +x ~/projects/marco/swpp_simple.py
```

### 8.3 Test the Script

```bash
cd ~/projects/marco
python swpp_simple.py "Add a simple hello world component"
```

You should see output showing each phase running with different models.

---

## Daily Workflow

### Morning Check (5 min)

```bash
cd ~/projects/marco
code .                    # Open VS Code
git status               # Check state
cat .swpp/current.json   # See last feature (if any)
```

### Building a Feature (30-60 min)

```bash
# Run automatic SWPP
python swpp_simple.py "Add URL input form with validation"

# Watch it:
# 1. Decompose into tasks (Claude Sonnet)
# 2. Generate plans (Gemini - cheaper)
# 3. Pause for your approval
# 4. Execute code (Claude Sonnet)
# 5. Review (Claude Sonnet)
```

### Quick Edits (via Continue)

```
1. Press Cmd+L to open Continue
2. Select appropriate model from dropdown
3. Ask your question or request changes
```

---

## Manual Mode: Using Continue Directly

When you want to work interactively without the script:

### Model Selection Guide

| Task | Select This Model | Why |
|------|-------------------|-----|
| "Plan a feature" | Gemini 2.5 Pro | Cheaper, good at planning |
| "Write this code" | Claude Sonnet 4.5 | Best code quality |
| "Review this for bugs" | Claude Opus 4.5 | Most thorough |
| "Simple refactor" | DeepSeek R1 | 95% cheaper |
| "Explain this code" | Gemini 2.5 Pro | Cheap, good explanations |

### Continue Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Cmd+L` | Open Continue chat |
| `Cmd+I` | Inline edit selected code |
| `Cmd+Shift+L` | Add selected code to chat |
| `Cmd+Shift+R` | Run custom command |

### Using Custom Commands

In Continue chat, type:

```
/plan Add user authentication
```

This runs the custom "plan" command you configured earlier.

```
/execute TASK-001.md
```

This runs the "execute" command.

```
/review [paste code or select it first]
```

---

## Automatic Mode: Using the SWPP Script

### Basic Usage

```bash
python swpp_simple.py "Feature description"
# or
python swpp_crew.py "Feature description"
```

### Expedite Presets

Both runners support `--fast` and `--balanced`:

```bash
# Fastest loop: lean decomposition/planning + auto-approve + review skipped
python swpp_simple.py --fast "Feature description"
python swpp_crew.py --fast "Feature description"

# Faster planning/execution but keep review enabled
python swpp_simple.py --balanced "Feature description"
python swpp_crew.py --balanced "Feature description"
```

Preset behavior:

- `--fast`: optimized for speed; auto-approves checkpoint and skips review by default
- `--balanced`: optimized for speed with quality check; auto-approves checkpoint and keeps review enabled
- In both modes you can still use `--auto-approve` and `--skip-review` explicitly

### Telemetry: Reading Run Metrics

`swpp_crew.py` writes per-run telemetry to `.swpp/metrics_YYYYMMDD_HHMMSS.json`.

Key fields to monitor:

- `phase_seconds`: runtime per phase (`decompose_and_plan`, `checkpoint`, `execute_and_test`, `review`)
- `tasks[]`: task-level timings, `high_risk`, `risk_signals`, and `test_strategy`
- `checkpoint`: whether auto-approve was used or forced to manual due to high-risk tasks
- `summary.status`: final outcome (`completed`, `failed_tests`, `cancelled`)

Quick tuning loop:

1. Find the slowest phase in `phase_seconds`.
2. If planning is slow, reduce scope or use `--balanced`/`--fast` for iteration.
3. If testing is slow, reduce task size and keep high-risk changes isolated.
4. If failures recur on similar signals, add those constraints to `.swpp/context.md`.

### Examples

```bash
# Simple feature
python swpp_simple.py "Add a button that saves user preferences"

# Complex feature
python swpp_simple.py "Add competitor URL scraping with retry logic and rate limiting"

# Bug fix
python swpp_simple.py "Fix the issue where form validation fails on empty strings"

# Balanced mode for production-like work
python swpp_crew.py --balanced "Add retry backoff for API client"
```

### Resuming After Editing Plans

If you stopped at the checkpoint to edit plans:

```bash
# Edit plans in .swpp/plans/
code .swpp/plans/TASK-001.md

# Then re-run - it will detect existing plans
python swpp_simple.py "Same feature description"
```

### Changing Models Mid-Project

Edit model configuration in `swpp_simple.py`:

```python
MODEL_CONFIG = {
    "orchestrator": {
        "provider": "anthropic",
        "model": "claude-opus-4-5-20251101",  # Upgrade for complex project
    },
    # ...
}
```

---

## Model Selection Strategy

### Budget Priority (~$15-20/month)

```python
MODEL_CONFIG = {
    "orchestrator": {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "planner":      {"provider": "google", "model": "gemini-2.5-pro-preview-05-06"},
    "executor":     {"provider": "deepseek", "model": "deepseek-reasoner"},
    "reviewer":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
}
```

### Quality Priority (~$50-80/month)

```python
MODEL_CONFIG = {
    "orchestrator": {"provider": "anthropic", "model": "claude-opus-4-5-20251101"},
    "planner":      {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "executor":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "reviewer":     {"provider": "anthropic", "model": "claude-opus-4-5-20251101"},
}
```

### Hybrid (Recommended for You)

```python
MODEL_CONFIG = {
    "orchestrator": {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "planner":      {"provider": "google", "model": "gemini-2.5-pro-preview-05-06"},
    "executor":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "reviewer":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
}
```

---

## Cost Management

### Monitor Your Spending

**Anthropic:**
- https://console.anthropic.com → Usage

**Google:**
- https://aistudio.google.com → Usage

**DeepSeek:**
- https://platform.deepseek.com → Usage

### Set Spending Limits

**Anthropic:**
1. Go to console.anthropic.com
2. Billing → Limits
3. Set monthly limit (e.g., $25)

**Google:**
1. Google Cloud Console → Billing
2. Set budget alerts

### Cost Per Feature (Estimates)

| Feature Size | Budget Stack | Hybrid Stack | Premium Stack |
|--------------|--------------|--------------|---------------|
| Small (2 tasks) | ~$0.20 | ~$0.50 | ~$1.50 |
| Medium (4 tasks) | ~$0.50 | ~$1.50 | ~$4.00 |
| Large (6 tasks) | ~$1.00 | ~$3.00 | ~$8.00 |

---

## Troubleshooting

### "API key not found"

```bash
# Check if variables are set
echo $ANTHROPIC_API_KEY
echo $GOOGLE_API_KEY

# If empty, re-add to shell profile and reload
source ~/.zshrc
```

### "Model not found" / "Invalid model"

Check model names in your config. Current model IDs:
- Claude: `claude-sonnet-4-5-20250929`, `claude-opus-4-5-20251101`
- Gemini: `gemini-2.5-pro-preview-05-06`
- DeepSeek: `deepseek-reasoner`

### "Rate limit exceeded"

Wait a minute and retry. Or:
- Switch to a different model temporarily
- Check your API tier limits

### "No files extracted from response"

The executor's output format wasn't recognized. Solutions:
1. Check the plan is specific about files to create
2. Run again (sometimes models vary)
3. Use Claude Sonnet instead of DeepSeek for executor

### Continue extension not showing models

1. Close VS Code completely
2. Re-open and wait 10 seconds
3. Check `~/.continue/config.json` for JSON syntax errors
4. Try removing and re-adding API keys

### Script hangs or is very slow

- Google/Gemini can be slow sometimes
- DeepSeek has variable latency
- Add timeout handling if needed

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│                    SWPP QUICK REFERENCE                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  AUTOMATIC MODE                                             │
│  $ python swpp_simple.py "Add user login"                   │
│  $ python swpp_crew.py "Add user login"                     │
│                                                             │
│  MANUAL MODE (Continue)                                     │
│  Cmd+L        → Open chat                                   │
│  Cmd+I        → Inline edit                                 │
│  Cmd+Shift+L  → Add code to chat                            │
│                                                             │
│  MODEL SELECTION                                            │
│  Planning     → Gemini 2.5 Pro (cheap)                      │
│  Coding       → Claude Sonnet 4.5 (quality)                 │
│  Review       → Claude Opus 4.5 (thorough)                  │
│  Simple tasks → DeepSeek R1 (very cheap)                    │
│                                                             │
│  FILES                                                      │
│  .swpp/context.md    → Project standards                    │
│  .swpp/plans/        → Generated plans                      │
│  swpp_simple.py      → Standalone runner                     │
│  swpp_crew.py        → CrewAI runner                         │
│                                                             │
│  COSTS (approx)                                             │
│  Small feature  → $0.50-1.50                                │
│  Medium feature → $1.50-4.00                                │
│  Monthly budget → $20-30                                    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Complete this setup** — Follow steps 1-8
2. **Test with a simple feature** — `python swpp_simple.py "Add hello world component"` or `python swpp_crew.py "Add hello world component"`
3. **Build MARCO's first feature** — `python swpp_simple.py "Add URL input form"` or `python swpp_crew.py "Add URL input form"`
4. **Refine your context.md** — Better context = better code
5. **Adjust models** — Find your cost/quality balance

---

*Guide Version 1.0 | February 2026*
