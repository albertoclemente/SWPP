# Complete SWPP Setup Guide
## VS Code + Cline Extension + Multi-Model Automation

**Version 1.0 | February 2026**

---

## Table of Contents

1. [Why Cline for SWPP](#1-why-cline-for-swpp)
2. [Prerequisites](#2-prerequisites)
3. [Step 1: Install VS Code](#step-1-install-vs-code)
4. [Step 2: Install Cline Extension](#step-2-install-cline-extension)
5. [Step 3: Get API Keys](#step-3-get-api-keys)
6. [Step 4: Configure Cline with Multiple Models](#step-4-configure-cline-with-multiple-models)
7. [Step 5: Install Python Dependencies](#step-5-install-python-dependencies)
8. [Step 6: Set Up Environment Variables](#step-6-set-up-environment-variables)
9. [Step 7: Create Your Project Structure](#step-7-create-your-project-structure)
10. [Step 8: Configure Cline Rules](#step-8-configure-cline-rules)
11. [Step 9: Set Up the SWPP Automation Script](#step-9-set-up-the-swpp-automation-script)
12. [Using Cline: Manual Mode](#using-cline-manual-mode)
13. [Using Cline: Plan and Act Modes](#using-cline-plan-and-act-modes)
14. [Using the SWPP Automation Script](#using-the-swpp-automation-script)
15. [Daily Workflow](#daily-workflow)
16. [Model Selection Strategy](#model-selection-strategy)
17. [Cost Management](#cost-management)
18. [Troubleshooting](#troubleshooting)
19. [Quick Reference Card](#quick-reference-card)

---

## 1. Why Cline for SWPP

### Cline vs Other Options

| Feature | Cline | Continue | Copilot |
|---------|-------|----------|---------|
| Multi-model support | ✅ All major providers | ✅ | ❌ Limited |
| **Plan mode** | ✅ Built-in | ❌ | ❌ |
| **Act mode** | ✅ Built-in | ❌ | ❌ |
| File editing with approval | ✅ | ✅ | ⚠️ |
| Terminal commands | ✅ | ❌ | ⚠️ |
| Browser automation | ✅ | ❌ | ❌ |
| Cost tracking | ✅ Per-task | ❌ | ❌ |
| MCP support | ✅ | ✅ | ⚠️ |
| Free | ✅ BYOK | ✅ BYOK | ❌ $10/mo |

### Why Cline is Perfect for SWPP

Cline has **built-in Plan and Act modes** that match SWPP's methodology:

```
SWPP Workflow          →    Cline Modes
─────────────────────────────────────────
1. Decompose feature   →    Plan Mode
2. Generate plans      →    Plan Mode  
3. Review plans        →    You review
4. Execute code        →    Act Mode
5. Review code         →    Plan Mode (review)
```

You don't need to switch tools or write custom prompts — Cline's modes do exactly what SWPP needs.

### What You're Setting Up

```
┌─────────────────────────────────────────────────────────────────┐
│                         YOUR SETUP                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   VS Code                                                       │
│   └── Cline Extension                                           │
│       │                                                         │
│       ├── API Providers (you configure):                        │
│       │   ├── Anthropic  → Claude Sonnet/Opus                  │
│       │   ├── Google     → Gemini 2.5 Pro                      │
│       │   ├── DeepSeek   → DeepSeek R1                         │
│       │   └── OpenRouter → Access 100+ models                  │
│       │                                                         │
│       ├── Plan Mode → Creates detailed implementation plans    │
│       ├── Act Mode  → Executes plans, writes code              │
│       │                                                         │
│       └── Features:                                             │
│           ├── File creation/editing (with approval)            │
│           ├── Terminal command execution                        │
│           ├── Browser automation for testing                    │
│           └── Real-time cost tracking                          │
│                                                                 │
│   Terminal                                                      │
│   └── swpp_simple.py (optional automation script)              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Prerequisites

Before starting, ensure you have:

- [ ] A computer (Mac, Windows, or Linux)
- [ ] Internet connection
- [ ] Credit card for API billing (most have free tiers)
- [ ] Basic familiarity with terminal/command line

### Time Required

| Step | Time |
|------|------|
| Install VS Code | 5 min |
| Install Cline | 2 min |
| Get API keys | 15 min |
| Configure Cline | 10 min |
| Set up project | 15 min |
| **Total** | **~50 minutes** |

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

```bash
code --version
# Should show version 1.84.0 or higher (required for Cline)
```

---

## Step 2: Install Cline Extension

### Method 1: From VS Code (Recommended)

1. Open VS Code
2. Press `Cmd+Shift+X` (Mac) or `Ctrl+Shift+X` (Windows/Linux)
3. Search for **"Cline"**
4. Find "Cline" by Cline Bot Inc (look for the robot icon)
5. Click **Install**

### Method 2: From Command Line

```bash
code --install-extension saoudrizwan.claude-dev
```

### Method 3: From Marketplace

1. Go to https://marketplace.visualstudio.com/items?itemName=saoudrizwan.claude-dev
2. Click "Install"
3. Allow it to open VS Code

### Verify Installation

1. Open VS Code
2. Look for the **Cline icon** in the left sidebar (robot icon)
3. Click it — you should see the Cline welcome panel

```
┌─────────────────────────────────────────┐
│  VS Code Sidebar                        │
│  ┌─────┐                                │
│  │ 📁  │ Explorer                       │
│  │ 🔍  │ Search                         │
│  │ 🔀  │ Source Control                 │
│  │ 🤖  │ Cline  ← Click this            │
│  │ ...  │                               │
│  └─────┘                                │
└─────────────────────────────────────────┘
```

---

## Step 3: Get API Keys

You need API keys from the providers you want to use. Get at least **Anthropic** (required) and optionally **Google** (for cheaper planning).

### 3.1 Anthropic (Claude) — Required

1. Go to https://console.anthropic.com
2. Sign up or log in
3. Click **API Keys** in the sidebar
4. Click **Create Key**
5. Name it "Cline-SWPP" and copy the key

```
Your key looks like: sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Pricing:**
- Sonnet 4.5: $3 input / $15 output per million tokens
- Opus 4.5: $5 input / $25 output per million tokens

**Tip:** New accounts often get $5 free credits.

### 3.2 Google (Gemini) — Recommended for Cost Savings

1. Go to https://aistudio.google.com/apikey
2. Sign in with Google account
3. Click **Create API Key**
4. Select a project (or create new)
5. Copy the key

```
Your key looks like: AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

**Pricing:**
- Gemini 2.5 Pro: ~$1.25 input / $5 output per million tokens
- **Free tier available** with generous limits

### 3.3 DeepSeek — Optional (Maximum Savings)

1. Go to https://platform.deepseek.com
2. Sign up with email
3. Go to API Keys section
4. Create a new key and copy it

```
Your key looks like: sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Pricing:**
- DeepSeek R1: $0.14 input / $0.55 output per million tokens
- **95% cheaper than Claude**

### 3.4 OpenRouter — Optional (Access to 100+ Models)

1. Go to https://openrouter.ai
2. Sign up
3. Go to Keys → Create Key
4. Copy the key

```
Your key looks like: sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Why OpenRouter:**
- Single API key for Claude, GPT, Gemini, Llama, Mistral, and more
- Automatic model switching if one is down
- Some free models available

### Store Your Keys Safely

Create a secure note or use a password manager:

```
ANTHROPIC_API_KEY=sk-ant-api03-...
GOOGLE_API_KEY=AIzaSy...
DEEPSEEK_API_KEY=sk-...
OPENROUTER_API_KEY=sk-or-v1-...
```

**⚠️ Never share API keys or commit them to git.**

---

## Step 4: Configure Cline with Multiple Models

### 4.1 Open Cline Settings

1. Click the **Cline icon** in the VS Code sidebar
2. Click the **gear icon (⚙️)** in the top-right of the Cline panel
3. This opens the settings view

### 4.2 Configure Your Primary Provider (Anthropic)

1. In the **API Provider** dropdown, select **Anthropic**
2. Paste your Anthropic API key
3. Select model: **claude-sonnet-4-5-20250929**
4. Click **Save** or **Done**

```
┌─────────────────────────────────────────────────────────────┐
│  Cline Settings                                             │
│                                                             │
│  API Provider: [Anthropic           ▼]                      │
│                                                             │
│  API Key: [sk-ant-api03-••••••••••••••]                    │
│                                                             │
│  Model:   [claude-sonnet-4-5-20250929  ▼]                  │
│           ├── claude-sonnet-4-5-20250929  (recommended)    │
│           ├── claude-opus-4-5-20251101    (most powerful)  │
│           └── claude-haiku-4-5-20251001   (fastest/cheap)  │
│                                                             │
│  [Save Settings]                                            │
└─────────────────────────────────────────────────────────────┘
```

### 4.3 How to Switch Models in Cline

Cline lets you switch providers/models anytime:

1. Click the **gear icon (⚙️)** in Cline panel
2. Change the **API Provider** dropdown
3. Enter the API key for that provider
4. Select the model
5. Save

**Quick switching workflow:**
```
Planning task    → Switch to Google/Gemini (cheaper)
Execution task   → Switch to Anthropic/Sonnet (quality)
Complex review   → Switch to Anthropic/Opus (thorough)
Simple utility   → Switch to DeepSeek (very cheap)
```

### 4.4 Provider Configuration Reference

#### Anthropic (Claude)
```
Provider: Anthropic
API Key:  sk-ant-api03-...
Models:   claude-sonnet-4-5-20250929 (recommended)
          claude-opus-4-5-20251101 (complex tasks)
          claude-haiku-4-5-20251001 (fast/cheap)
```

#### Google (Gemini)
```
Provider: Google Gemini
API Key:  AIzaSy...
Models:   gemini-2.5-pro-preview-05-06 (recommended)
          gemini-2.5-flash (faster/cheaper)
```

#### DeepSeek
```
Provider: OpenAI Compatible
Base URL: https://api.deepseek.com/v1
API Key:  sk-...
Model ID: deepseek-reasoner (for R1)
          deepseek-chat (for V3)
```

#### OpenRouter
```
Provider: OpenRouter
API Key:  sk-or-v1-...
Models:   anthropic/claude-sonnet-4.5
          google/gemini-2.5-pro
          deepseek/deepseek-r1
          meta-llama/llama-3.3-70b
```

### 4.5 Verify Configuration

1. Open Cline panel
2. Type a simple message: "Hello, what model are you?"
3. It should respond and you'll see the cost in the panel

```
┌─────────────────────────────────────────────────────────────┐
│  Cline                                          ⚙️  [...]   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  You: Hello, what model are you?                            │
│                                                             │
│  Cline: I'm Claude Sonnet 4.5, running through the Cline   │
│  extension. How can I help you today?                       │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│  Tokens: 45 in / 23 out | Cost: $0.0005                    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Step 5: Install Python Dependencies

This is only needed if you want to use the **automatic SWPP script**. Skip to Step 7 if you'll only use Cline manually.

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

### 5.3 Verify Installation

```bash
python3 -c "import anthropic; print('Anthropic OK')"
python3 -c "import google.generativeai; print('Google OK')"
python3 -c "import openai; print('OpenAI OK')"
```

---

## Step 6: Set Up Environment Variables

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
export OPENROUTER_API_KEY="sk-or-v1-your-key-here"
```

Save (`Ctrl+O`, `Enter`, `Ctrl+X`) and reload:

```bash
source ~/.zshrc  # or ~/.bashrc
```

### Windows (PowerShell)

```powershell
# Permanent (run as administrator)
[System.Environment]::SetEnvironmentVariable("ANTHROPIC_API_KEY", "sk-ant-...", "User")
[System.Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "AIzaSy...", "User")
[System.Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "sk-...", "User")
```

### Verify

```bash
echo $ANTHROPIC_API_KEY
# Should print your key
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
mkdir -p src/{agents,components,lib,types,services}
mkdir -p .swpp/plans

# Initialize npm (for TypeScript/React project)
npm init -y
```

### 7.2 Create the SWPP Context File

This tells Cline about your project standards.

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

### 7.3 Create .gitignore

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

# SWPP
.swpp/reports/

# API Keys (never commit these!)
*.key
EOF
```

### 7.4 Open Project in VS Code

```bash
code ~/projects/marco
```

---

## Step 8: Configure Cline Rules

Cline supports a `.clinerules` file that sets project-specific behavior.

### 8.1 Create .clinerules File

```bash
cat > ~/projects/marco/.clinerules << 'EOF'
# MARCO Project - Cline Rules

# Project Context
Read .swpp/context.md before starting any task to understand project standards.

# Planning Rules
When asked to plan a feature:
1. First read .swpp/context.md
2. Break into 2-5 discrete tasks
3. Identify dependencies between tasks
4. Save plans to .swpp/plans/TASK-XXX.md
5. Use the plan template format

# Execution Rules
When implementing code:
1. Only modify files specified in the approved plan
2. Follow coding standards in .swpp/context.md exactly
3. Include proper error handling
4. Add helpful comments for complex logic
5. Commit after each task with message: "feat: [task name] [TASK-XXX]"

# Code Style
- Use TypeScript strict mode
- No `any` types
- Named exports only (no default exports)
- Function declarations for React components
- async/await only (no .then() chains)

# Review Behavior
Ask for my approval before:
- Creating new files
- Modifying existing files
- Running terminal commands
- Making architectural decisions

# Communication
- Be concise
- Show file paths when referencing code
- Explain your reasoning for non-obvious decisions
- Ask clarifying questions if requirements are ambiguous
EOF
```

### 8.2 Create Plan Template

```bash
cat > ~/projects/marco/.swpp/plans/TEMPLATE.md << 'EOF'
# TASK-XXX: [Task Name]

## Metadata
- Created: [Date]
- Status: DRAFT | APPROVED | EXECUTING | COMPLETE
- Complexity: LOW | MEDIUM | HIGH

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
EOF
```

---

## Step 9: Set Up the SWPP Automation Script

This optional script automates the full SWPP workflow with multiple models.

### 9.1 Create the Script

Create `swpp_simple.py` in your project root:

```bash
touch ~/projects/marco/swpp_simple.py
```

Open in VS Code and paste the following:

```python
#!/usr/bin/env python3
"""
SWPP Automatic Orchestrator for Cline Users
Multi-model support: Claude, Gemini, DeepSeek

Usage: python swpp_simple.py "Your feature description"

This script automates what you'd do manually in Cline:
1. Decompose feature (Plan mode)
2. Generate detailed plans (Plan mode)
3. Execute code (Act mode)
4. Review implementation (Plan mode)
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

# =============================================================================
# API CLIENTS
# =============================================================================

def get_anthropic_client():
    from anthropic import Anthropic
    return Anthropic()

def get_google_client():
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    return genai

def get_deepseek_client():
    from openai import OpenAI
    return OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com/v1"
    )

# =============================================================================
# MODEL CONFIGURATION
# =============================================================================

# Hybrid stack optimized for cost (~$20/month)
MODEL_CONFIG = {
    "orchestrator": {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "planner":      {"provider": "google", "model": "gemini-2.5-pro-preview-05-06"},
    "executor":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "reviewer":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
}

# Premium stack for quality (~$77/month)
# MODEL_CONFIG = {
#     "orchestrator": {"provider": "anthropic", "model": "claude-opus-4-5-20251101"},
#     "planner":      {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
#     "executor":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
#     "reviewer":     {"provider": "anthropic", "model": "claude-opus-4-5-20251101"},
# }

# Budget stack for maximum savings (~$14/month)
# MODEL_CONFIG = {
#     "orchestrator": {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
#     "planner":      {"provider": "deepseek", "model": "deepseek-chat"},
#     "executor":     {"provider": "deepseek", "model": "deepseek-chat"},
#     "reviewer":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
# }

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
    config = MODEL_CONFIG[role]
    provider = config["provider"]
    model = config["model"]
    
    print(f"   📡 {role}: {provider}/{model}")
    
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
        model_instance = genai.GenerativeModel(model, system_instruction=system_prompt)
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
    
    raise ValueError(f"Unknown provider: {provider}")

# =============================================================================
# PROMPTS
# =============================================================================

DECOMPOSE_SYSTEM = "You are an expert software architect. Output only valid JSON."

DECOMPOSE_PROMPT = """Decompose this feature into discrete tasks.

PROJECT CONTEXT:
{context}

FILE STRUCTURE:
{file_tree}

FEATURE: {feature}

Output JSON only:
{{
  "feature": "...",
  "tasks": [
    {{
      "id": "TASK-001",
      "name": "Short name",
      "description": "What this does",
      "requires": [],
      "provides": ["ExportedThing"],
      "files": ["src/path/file.ts"],
      "complexity": "LOW|MEDIUM|HIGH"
    }}
  ]
}}"""

PLAN_SYSTEM = "You are a senior developer. Create detailed implementation plans."

PLAN_PROMPT = """Create plan for:

CONTEXT: {context}

TASK: {task_id} - {task_name}
DESCRIPTION: {task_description}
DEPENDS ON: {requires}
PROVIDES: {provides}

EXISTING CODE:
{relevant_code}

Output a detailed plan with:
# {task_id}: {task_name}

## Files to Create/Modify
| Action | File | Purpose |
|--------|------|---------|

## Implementation Steps
### Step 1: ...

## Error Handling
...

## Complexity: {complexity}"""

EXECUTE_SYSTEM = "You are a precise developer. Output complete file contents."

EXECUTE_PROMPT = """Implement this plan:

STANDARDS: {context}

PLAN:
{plan}

Output each file as:
=== FILE: path/to/file.ts ===
[contents]
=== END FILE ===

Then:
=== REPORT ===
Files created: [list]
Issues: [any]
=== END REPORT ==="""

REVIEW_SYSTEM = "You are a thorough code reviewer."

REVIEW_PROMPT = """Review implementation:

PLAN: {plan}
CODE: {code}
STANDARDS: {context}

Output:
## Review: {task_id}
**Status: PASS / FAIL**
### Issues: ...
### Suggestions: ..."""

# =============================================================================
# HELPERS
# =============================================================================

def get_file_tree(max_depth=3):
    lines = []
    def walk(path, prefix="", depth=0):
        if depth > max_depth:
            return
        try:
            items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        except PermissionError:
            return
        for i, item in enumerate(items):
            if item.name.startswith('.') and item.name != '.swpp':
                continue
            if item.name in ['node_modules', '__pycache__', 'venv', 'dist']:
                continue
            is_last = i == len(items) - 1
            lines.append(f"{prefix}{'└── ' if is_last else '├── '}{item.name}")
            if item.is_dir():
                walk(item, prefix + ('    ' if is_last else '│   '), depth + 1)
    walk(PROJECT_ROOT)
    return '\n'.join(lines[:100])

def read_file(path):
    try:
        return path.read_text()
    except:
        return ""

def get_code(files):
    parts = []
    for f in files:
        path = PROJECT_ROOT / f
        if path.exists():
            parts.append(f"=== {f} ===\n{read_file(path)}")
    return '\n\n'.join(parts) if parts else "No existing code."

def parse_files(response):
    files = {}
    current = None
    content = []
    for line in response.split('\n'):
        if line.startswith('=== FILE:'):
            if current:
                files[current] = '\n'.join(content)
            current = line.replace('=== FILE:', '').replace('===', '').strip()
            content = []
        elif line.strip() == '=== END FILE ===' and current:
            files[current] = '\n'.join(content)
            current = None
            content = []
        elif current:
            content.append(line)
    return files

def write_files(files):
    for path, content in files.items():
        p = PROJECT_ROOT / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        print(f"   ✅ {path}")

def git_commit(msg):
    subprocess.run(["git", "add", "-A"], cwd=PROJECT_ROOT, capture_output=True)
    subprocess.run(["git", "commit", "-m", msg], cwd=PROJECT_ROOT, capture_output=True)
    print(f"   📝 Committed: {msg}")

# =============================================================================
# SWPP PHASES
# =============================================================================

def phase_decompose(feature):
    print("\n" + "="*60)
    print("📋 PHASE 1: DECOMPOSE")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or "No context."
    response = call_model("orchestrator", DECOMPOSE_SYSTEM,
        DECOMPOSE_PROMPT.format(context=context, file_tree=get_file_tree(), feature=feature))
    
    try:
        start, end = response.find('{'), response.rfind('}') + 1
        tasks = json.loads(response[start:end]).get('tasks', [])
        print(f"\n   ✅ {len(tasks)} tasks:")
        for t in tasks:
            print(f"      • {t['id']}: {t['name']}")
        return tasks
    except:
        print("   ❌ Parse failed")
        return []

def phase_plan(tasks):
    print("\n" + "="*60)
    print("📝 PHASE 2: PLAN")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or ""
    plans = {}
    
    for t in tasks:
        print(f"\n   Planning {t['id']}...")
        plan = call_model("planner", PLAN_SYSTEM, PLAN_PROMPT.format(
            context=context, task_id=t['id'], task_name=t['name'],
            task_description=t['description'], requires=t.get('requires', []),
            provides=t.get('provides', []), relevant_code=get_code(t.get('files', [])),
            complexity=t.get('complexity', 'MEDIUM')))
        
        (PLANS_DIR / f"{t['id']}.md").write_text(plan)
        plans[t['id']] = plan
        print(f"   ✅ {t['id']}.md")
    
    return plans

def phase_execute(tasks, plans):
    print("\n" + "="*60)
    print("⚡ PHASE 3: EXECUTE")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or ""
    
    for t in tasks:
        print(f"\n   Executing {t['id']}...")
        response = call_model("executor", EXECUTE_SYSTEM,
            EXECUTE_PROMPT.format(context=context, plan=plans.get(t['id'], "")))
        
        files = parse_files(response)
        if files:
            write_files(files)
            git_commit(f"feat: {t['name']} [{t['id']}]")

def phase_review(tasks, plans):
    print("\n" + "="*60)
    print("🔎 PHASE 4: REVIEW")
    print("="*60)
    
    context = read_file(CONTEXT_FILE) or ""
    results = []
    
    for t in tasks:
        print(f"\n   Reviewing {t['id']}...")
        review = call_model("reviewer", REVIEW_SYSTEM, REVIEW_PROMPT.format(
            plan=plans.get(t['id'], ""), code=get_code(t.get('files', [])),
            context=context, task_id=t['id']))
        
        status = "PASS" if "PASS" in review.upper() and "FAIL" not in review.upper() else "NEEDS_ATTENTION"
        results.append((t['id'], status))
        print(f"   {'✅' if status == 'PASS' else '⚠️'} {t['id']}: {status}")
    
    return results

# =============================================================================
# MAIN
# =============================================================================

def run(feature):
    print("\n" + "="*60)
    print("🚀 SWPP AUTOMATIC EXECUTION")
    print(f"   Feature: {feature}")
    print("="*60)
    
    SWPP_DIR.mkdir(exist_ok=True)
    PLANS_DIR.mkdir(exist_ok=True)
    
    # Phase 1
    tasks = phase_decompose(feature)
    if not tasks:
        return
    
    (SWPP_DIR / "current.json").write_text(json.dumps({"feature": feature, "tasks": tasks}, indent=2))
    
    # Phase 2
    plans = phase_plan(tasks)
    
    # Checkpoint
    print("\n" + "="*60)
    print("🛑 CHECKPOINT: Review .swpp/plans/")
    print("="*60)
    for f in sorted(PLANS_DIR.glob("TASK-*.md")):
        print(f"   📄 {f.name}")
    
    if input("\n   Approve? [y/n]: ").strip().lower() != 'y':
        print("   Cancelled.")
        return
    
    # Phase 3 & 4
    phase_execute(tasks, plans)
    results = phase_review(tasks, plans)
    
    # Summary
    print("\n" + "="*60)
    print("✨ COMPLETE")
    print("="*60)
    passed = sum(1 for _, s in results if s == "PASS")
    print(f"   Tasks: {len(tasks)} | Passed: {passed}/{len(results)}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python swpp_simple.py "Feature description"')
        sys.exit(1)
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("❌ ANTHROPIC_API_KEY not set")
        sys.exit(1)
    
    run(" ".join(sys.argv[1:]))
```

### 9.2 Make Executable

```bash
chmod +x ~/projects/marco/swpp_simple.py
```

---

## Using Cline: Manual Mode

For quick tasks, use Cline directly without the script.

### Basic Chat

1. Click Cline icon in sidebar
2. Type your request
3. Cline responds and may suggest file changes
4. Review and approve each change

```
┌─────────────────────────────────────────────────────────────┐
│  Cline                                                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  You: Create a simple React button component                │
│                                                             │
│  Cline: I'll create a Button component for you.             │
│                                                             │
│  📄 Creating: src/components/button.tsx                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ export interface ButtonProps {                       │   │
│  │   label: string;                                     │   │
│  │   onClick: () => void;                               │   │
│  │ }                                                    │   │
│  │                                                      │   │
│  │ export function Button({ label, onClick }: ...) {    │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  [✓ Approve]  [✗ Reject]  [Edit]                           │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│  Tokens: 234 in / 156 out | Cost: $0.0023                  │
└─────────────────────────────────────────────────────────────┘
```

### Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Open Cline panel | Click sidebar icon |
| New conversation | Click + button |
| Cancel current task | Click ⏹ button |
| Open settings | Click ⚙️ button |

---

## Using Cline: Plan and Act Modes

This is where Cline shines for SWPP workflows.

### Plan Mode

Use Plan mode to create detailed implementation plans without writing code.

**How to trigger:**
```
You: Plan how to add user authentication to this project.
     Don't implement yet, just create a detailed plan.
```

Or explicitly:
```
You: [Plan Mode] Add a WebScraperAgent that extracts competitor data
```

**What Cline does:**
1. Analyzes your codebase
2. Creates a step-by-step plan
3. Lists files to create/modify
4. Identifies dependencies
5. Does NOT write any code yet

**Example output:**
```
Cline: Here's my plan for implementing WebScraperAgent:

## Files to Create
1. src/agents/web-scraper.ts - Main scraper agent
2. src/types/scraper.ts - Type definitions
3. src/lib/fetch-utils.ts - HTTP utilities

## Implementation Steps

### Step 1: Create Types (src/types/scraper.ts)
- ScraperConfig interface
- ScraperResult interface  
- ScraperError class

### Step 2: Create Fetch Utilities
- fetchWithRetry() function
- parseHTML() function

### Step 3: Create WebScraperAgent
- Constructor with config
- scrape(url) method
- parseResults() method

## Dependencies
- Requires: Nothing (foundation task)
- Provides: WebScraperAgent, ScraperResult type

Shall I proceed with implementation?
```

### Act Mode

Use Act mode to execute a plan and write code.

**How to trigger:**
```
You: Now implement the plan you just created.
```

Or:
```
You: [Act Mode] Implement the WebScraperAgent based on the plan above
```

**What Cline does:**
1. Creates files one by one
2. Shows you each file for approval
3. Runs terminal commands if needed
4. Commits after completion (if configured)

### SWPP Workflow with Plan/Act Modes

```
Step 1: Decompose (Plan Mode)
─────────────────────────────
You: Plan how to add competitor analysis feature to MARCO.
     Break it into discrete tasks.
     Save to .swpp/plans/

Cline: [Creates task breakdown, saves plans]

Step 2: Review Plans
─────────────────────────────
You: [Read .swpp/plans/*.md, edit if needed]

Step 3: Execute (Act Mode)
─────────────────────────────
You: Implement TASK-001 from .swpp/plans/TASK-001.md
     Follow the plan exactly.

Cline: [Creates/modifies files with your approval]

Step 4: Review (Plan Mode)
─────────────────────────────
You: Review the code you just wrote for TASK-001.
     Check for bugs and standards compliance.

Cline: [Analyzes code, reports issues]

Step 5: Repeat for remaining tasks
```

### Switching Models Mid-Task

For cost optimization, switch models between phases:

```
PLANNING PHASE (Gemini - cheaper):
1. Click ⚙️ → Change to Google Gemini
2. "Plan the authentication feature"

EXECUTION PHASE (Claude - quality):
1. Click ⚙️ → Change to Anthropic Claude
2. "Implement the plan"

REVIEW PHASE (Claude Opus - thorough):
1. Click ⚙️ → Change to Claude Opus
2. "Review the implementation"
```

---

## Using the SWPP Automation Script

The script automates the entire workflow with automatic model switching.

### Which runner should I choose?

| If you want... | Choose | Why |
|---|---|---|
| Quick automation with minimal setup | `swpp_simple.py` | Lightweight script and fewer dependencies |
| CrewAI-based orchestration alongside Cline workflows | `swpp_crew.py` | Better fit for structured agent/task execution |
| Easier troubleshooting for script behavior | `swpp_simple.py` | Direct execution path |
| More extensible multi-agent framework patterns | `swpp_crew.py` | Crew abstractions for scaling behavior |
| Spec-driven planning (SpecKit) + SWPP execution | `swpp_speckit.py` | Uses SpecKit for planning, SWPP agents for coding |
| Highest quality specs before coding | `swpp_speckit.py` | User stories, data models, API contracts generated first |

### Basic Usage

```bash
cd ~/projects/marco
python swpp_simple.py "Add competitor URL input form with validation"
# or
python swpp_crew.py "Add competitor URL input form with validation"
# or (requires specify + claude CLIs)
python swpp_speckit.py "Add competitor URL input form with validation"
```

### What Happens

```
$ python swpp_simple.py "Add URL input form"

============================================================
🚀 SWPP AUTOMATIC EXECUTION
   Feature: Add URL input form
============================================================

============================================================
📋 PHASE 1: DECOMPOSE
============================================================
   📡 orchestrator: anthropic/claude-sonnet-4-5-20250929

   ✅ 3 tasks:
      • TASK-001: Create URL input component
      • TASK-002: Add validation logic
      • TASK-003: Connect to form state

============================================================
📝 PHASE 2: PLAN
============================================================

   Planning TASK-001...
   📡 planner: google/gemini-2.5-pro-preview-05-06
   ✅ TASK-001.md

   Planning TASK-002...
   📡 planner: google/gemini-2.5-pro-preview-05-06
   ✅ TASK-002.md

   Planning TASK-003...
   📡 planner: google/gemini-2.5-pro-preview-05-06
   ✅ TASK-003.md

============================================================
🛑 CHECKPOINT: Review .swpp/plans/
============================================================
   📄 TASK-001.md
   📄 TASK-002.md
   📄 TASK-003.md

   Approve? [y/n]: y

============================================================
⚡ PHASE 3: EXECUTE
============================================================

   Executing TASK-001...
   📡 executor: anthropic/claude-sonnet-4-5-20250929
   ✅ src/components/url-input.tsx
   ✅ src/types/url-input.ts
   📝 Committed: feat: Create URL input component [TASK-001]

   [continues for each task...]

============================================================
🔎 PHASE 4: REVIEW
============================================================

   Reviewing TASK-001...
   ✅ TASK-001: PASS

   Reviewing TASK-002...
   ✅ TASK-002: PASS

   Reviewing TASK-003...
   ⚠️ TASK-003: NEEDS_ATTENTION

============================================================
✨ COMPLETE
============================================================
   Tasks: 3 | Passed: 2/3
```

### Customize Model Selection

Edit model configuration in `swpp_simple.py` (or model setup in `swpp_crew.py`):

```python
# Budget stack (~$14/month)
MODEL_CONFIG = {
    "orchestrator": {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
    "planner":      {"provider": "deepseek", "model": "deepseek-chat"},
    "executor":     {"provider": "deepseek", "model": "deepseek-chat"},
    "reviewer":     {"provider": "anthropic", "model": "claude-sonnet-4-5-20250929"},
}
```

---

## Daily Workflow

### Morning Routine (5 min)

```bash
cd ~/projects/marco
code .                      # Open VS Code
git status                  # Check state
cat .swpp/current.json      # See last feature
```

### Building a Feature

**Option A: Fully Automatic (30-60 min)**
```bash
python swpp_simple.py "Add competitor scraping with retry logic"
# or
python swpp_crew.py "Add competitor scraping with retry logic"
# Review plans when prompted
# Watch it build
```

**Option B: Semi-Manual with Cline (more control)**
```
1. Open Cline
2. Switch to Gemini (cheaper)
3. "Plan the scraping feature, save to .swpp/plans/"
4. Review plans, edit if needed
5. Switch to Claude Sonnet
6. "Implement TASK-001 from .swpp/plans/TASK-001.md"
7. Approve file changes
8. Repeat for each task
```

**Option C: Quick Edits**
```
1. Open Cline
2. "Fix the bug where URL validation fails on empty strings"
3. Approve changes
```

### End of Session

```bash
git status                  # Check uncommitted changes
git add -A && git commit -m "WIP: [description]"
```

---

## Model Selection Strategy

### When to Use Each Model

| Task Type | Recommended Model | Why |
|-----------|-------------------|-----|
| Decomposition | Claude Sonnet | Good reasoning, moderate cost |
| Planning | Gemini 2.5 Pro | 75% cheaper, good at planning |
| Complex planning | Claude Sonnet | Better code understanding |
| Execution | Claude Sonnet | Best code quality |
| Simple utilities | DeepSeek R1 | 95% cheaper |
| Review | Claude Sonnet | Good enough for MVP |
| Production review | Claude Opus | Catches edge cases |

### Cost Comparison

| Stack | Monthly Cost | Best For |
|-------|--------------|----------|
| Budget | ~$14 | Learning, prototypes |
| Hybrid | ~$20 | Your situation (recommended) |
| Premium | ~$77 | Client projects |

---

## Cost Management

### Track Spending

**Cline shows costs per message:**
```
Tokens: 234 in / 156 out | Cost: $0.0023
```

**API Dashboards:**
- Anthropic: https://console.anthropic.com → Usage
- Google: https://aistudio.google.com → Usage
- DeepSeek: https://platform.deepseek.com → Usage

### Set Limits

**Anthropic:**
1. console.anthropic.com → Billing → Limits
2. Set monthly limit (e.g., $25)

### Cost Per Feature

| Feature Size | Budget | Hybrid | Premium |
|--------------|--------|--------|---------|
| Small (2 tasks) | ~$0.20 | ~$0.50 | ~$1.50 |
| Medium (4 tasks) | ~$0.50 | ~$1.50 | ~$4.00 |
| Large (6 tasks) | ~$1.00 | ~$3.00 | ~$8.00 |

---

## Troubleshooting

### "API key invalid"

```bash
# Check if set correctly
echo $ANTHROPIC_API_KEY

# Should start with sk-ant-api03-
# If wrong, re-export and restart VS Code
```

### "Model not found"

Check model names:
- Claude: `claude-sonnet-4-5-20250929`, `claude-opus-4-5-20251101`
- Gemini: `gemini-2.5-pro-preview-05-06`
- DeepSeek: `deepseek-reasoner`, `deepseek-chat`

### Cline not responding

1. Check internet connection
2. Restart VS Code
3. Check API key in Cline settings
4. Try a different model

### "No files extracted"

The executor output wasn't formatted correctly:
1. Run again (models can vary)
2. Make the plan more specific
3. Use Claude Sonnet instead of DeepSeek for execution

### High costs

- Switch to Gemini for planning
- Use DeepSeek for simple tasks
- Check for runaway loops in Cline
- Set spending limits in API dashboards

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│                    SWPP + CLINE REFERENCE                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  AUTOMATIC MODE                                             │
│  $ python swpp_simple.py "Add user login"                   │
│  $ python swpp_crew.py "Add user login"                     │
│                                                             │
│  MANUAL MODE (Cline)                                        │
│  Plan:    "Plan [feature], save to .swpp/plans/"           │
│  Execute: "Implement TASK-001 from .swpp/plans/"           │
│  Review:  "Review the code for bugs"                        │
│                                                             │
│  MODEL SWITCHING (click ⚙️ in Cline)                        │
│  Planning     → Google Gemini (cheap)                       │
│  Execution    → Claude Sonnet (quality)                     │
│  Review       → Claude Opus (thorough)                      │
│  Simple tasks → DeepSeek (very cheap)                       │
│                                                             │
│  KEY FILES                                                  │
│  .swpp/context.md    → Project standards                    │
│  .swpp/plans/        → Generated plans                      │
│  .clinerules         → Cline behavior rules                 │
│  swpp_simple.py      → Standalone automation script         │
│  swpp_crew.py        → CrewAI automation script             │
│                                                             │
│  CLINE FEATURES                                             │
│  ✓ File creation (with approval)                           │
│  ✓ Terminal commands (with approval)                        │
│  ✓ Browser automation                                       │
│  ✓ Cost tracking per message                                │
│  ✓ Plan + Act modes                                         │
│                                                             │
│  COSTS (hybrid stack)                                       │
│  Small feature  → $0.50                                     │
│  Medium feature → $1.50                                     │
│  Monthly budget → $20                                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Complete setup** — Follow Steps 1-8
2. **Test Cline** — Ask it a simple question
3. **Try Plan mode** — "Plan a hello world component"
4. **Try Act mode** — "Implement the plan"
5. **Build MARCO** — `python swpp_simple.py "Add URL input form"` or `python swpp_crew.py "Add URL input form"`

---

*Guide Version 1.0 | February 2026*
*For Cline extension v3.32+*
