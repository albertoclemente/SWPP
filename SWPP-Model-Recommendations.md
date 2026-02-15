# SWPP Agent Model Recommendations

## February 2026 | Based on Current Benchmarks & Pricing

---

## Executive Summary

Based on the latest benchmarks (SWE-bench, GPQA, Terminal-Bench 2.0) and real-world developer feedback, here are the optimal model assignments for each SWPP agent role:

| Agent Role | Primary Recommendation | Budget Alternative | Rationale |
|------------|----------------------|-------------------|-----------|
| **Orchestrator** | Claude Opus 4.5/4.6 | Claude Sonnet 4.5 | Needs highest reasoning for decomposition |
| **Planning Agents** | Claude Sonnet 4.5 | Gemini 2.5 Pro | Best balance of reasoning + speed |
| **Execution Agents** | Claude Sonnet 4.5 | DeepSeek R1 | Reliable code generation at scale |
| **Review Agents** | Claude Opus 4.5 | Claude Sonnet 4.5 | Catches edge cases others miss |

---

## Detailed Analysis by Agent Role

### 1. ORCHESTRATOR

**Primary: Claude Opus 4.5 ($5/$25 per M tokens) or Opus 4.6 ($5/$25)**

The Orchestrator handles the most cognitively demanding tasks:
- Feature decomposition into discrete tasks
- Dependency graph analysis
- Conflict detection between plans
- Execution queue management

**Why Opus:**
- **37.6% on ARC-AGI-2** (vs Sonnet's 13.6%) — nearly 3x better at novel problem-solving
- **State-of-the-art on multi-step reasoning** — critical for dependency analysis
- **72.7% on OSWorld** for agentic computer use
- Opus 4.6 adds **1M token context** (beta) — can hold entire project context
- GitHub reports Opus "cuts token usage in half" for same tasks — offsets higher price

**Budget Alternative: Claude Sonnet 4.5 ($3/$15)**

If cost is critical, Sonnet 4.5 can handle orchestration for simpler projects. You'll need to provide more explicit task boundaries and be more hands-on with dependency declarations.

**When to Use What:**
- **Opus**: Complex features (5+ tasks), cross-cutting concerns, architectural decisions
- **Sonnet**: Simple features (2-3 tasks), well-defined scope, clear dependencies

---

### 2. PLANNING AGENTS

**Primary: Claude Sonnet 4.5 ($3/$15 per M tokens)**

Planning agents need to:
- Read and understand existing codebase
- Produce detailed implementation plans
- Identify file modifications and dependencies
- Estimate complexity accurately

**Why Sonnet 4.5:**
- **77.2% on SWE-bench Verified** — industry-leading for real-world coding tasks
- **Fast response times** — critical when running multiple agents in parallel
- **41.5% Important comments** in code review benchmarks (up from 35.3% in Sonnet 4)
- Excellent at maintaining context across large codebases
- "Hybrid reasoning" explores alternative approaches naturally
- **Cost-effective at scale** — planning phase spawns multiple agents simultaneously

**Budget Alternative: Gemini 2.5 Pro ($1.25/$5 per M tokens)**

- **1M token context window** — can ingest entire monorepos
- **73.1% on SWE-bench** — competitive with Sonnet
- 75% cheaper than Sonnet
- Ranked #1 on LMArena for coding tasks
- Better Google ecosystem integration (if using Google Cloud)

**Rationale:**

Sonnet 4.5 edges out Gemini for planning because:
1. Better at "thinking aloud" and explaining implementation approach
2. More consistent with Claude Code / Claude API ecosystem
3. GitHub Copilot, Cursor, and most AI coding tools default to Claude

However, if you're running 10+ parallel planning agents regularly, Gemini's cost advantage becomes significant (~75% savings).

---

### 3. EXECUTION AGENTS

**Primary: Claude Sonnet 4.5 ($3/$15 per M tokens)**

Execution agents need to:
- Implement code following an approved plan
- Follow project standards exactly
- Handle edge cases and error handling
- Produce clean, tested code

**Why Sonnet 4.5:**
- **92% success rate on complex multi-file tasks** (per real-world testing)
- Generates clean, well-commented code
- Follows instructions precisely (critical for SWPP's plan-based execution)
- Integrated well with VS Code Agent Mode, Cursor, Claude Code
- Reliable — less "hallucination" of file paths and function names

**Budget Alternative: DeepSeek R1 ($0.14/$0.55 per M tokens)**

- **71.4% Aider score** — excellent for routine coding
- **95% cheaper than Sonnet** — massive cost savings
- Open source — can self-host for zero API costs
- Excellent at backend logic and algorithms
- Chain-of-Thought reasoning catches errors before output

**When to Use What:**
- **Sonnet 4.5**: Production-critical code, complex integrations, frontend work
- **DeepSeek R1**: Backend utilities, scripts, routine CRUD operations, high-volume tasks

**Hybrid Strategy:**

For cost optimization, consider:
```
If task.complexity == "LOW" or task.type == "backend_utility":
    use DeepSeek R1
Else:
    use Claude Sonnet 4.5
```

This can reduce execution costs by 60-70% for typical projects.

---

### 4. REVIEW AGENTS

**Primary: Claude Opus 4.5 ($5/$25 per M tokens)**

Review agents need to:
- Detect conflicts between plans
- Verify code quality and standards compliance
- Catch edge cases and bugs
- Ensure architectural coherence

**Why Opus:**
- **Catches bugs Sonnet misses** — explicitly noted in CodeRabbit benchmarks
- Better at "deep analysis" of code structure
- Finds issues "beyond the tracked bug" — surfaces unexpected problems
- More thorough — "methodically reasons through problems"
- **67% cheaper than Opus 4.1** ($5/$25 vs $15/$75) — now viable for regular reviews

**Budget Alternative: Claude Sonnet 4.5 ($3/$15)**

Sonnet 4.5's code review capabilities are strong:
- 41.5% Important comment rate (approaching Opus's ~50%)
- "Finds critical issues anywhere they lurk"
- 3x cheaper than Opus

**Rationale:**

Use Opus for Review because this is where catching errors matters most. A bug that slips through review compounds into integration failures, rework, and debugging time. The incremental cost of Opus (~$2 per M tokens more than Sonnet) is trivial compared to hours spent on a missed edge case.

However, for low-stakes or rapid iteration phases, Sonnet provides excellent review quality at lower cost.

---

## Cost Analysis: Monthly Estimates

Based on typical SWPP usage (building one medium feature per week):

### Premium Stack (Maximum Quality)
| Agent | Model | Est. Monthly Tokens | Monthly Cost |
|-------|-------|-------------------|--------------|
| Orchestrator | Opus 4.5 | 500K in / 200K out | ~$7.50 |
| Planning (4 parallel) | Sonnet 4.5 | 2M in / 800K out | ~$18 |
| Execution (4 sequential) | Sonnet 4.5 | 3M in / 2M out | ~$39 |
| Review | Opus 4.5 | 1M in / 300K out | ~$12.50 |
| **Total** | | | **~$77/month** |

### Hybrid Stack (Optimized Cost)
| Agent | Model | Est. Monthly Tokens | Monthly Cost |
|-------|-------|-------------------|--------------|
| Orchestrator | Sonnet 4.5 | 500K in / 200K out | ~$4.50 |
| Planning (4 parallel) | Gemini 2.5 Pro | 2M in / 800K out | ~$6.50 |
| Execution (4 sequential) | DeepSeek R1 | 3M in / 2M out | ~$1.50 |
| Review | Sonnet 4.5 | 1M in / 300K out | ~$7.50 |
| **Total** | | | **~$20/month** |

### Budget Stack (Minimum Viable)
| Agent | Model | Est. Monthly Tokens | Monthly Cost |
|-------|-------|-------------------|--------------|
| Orchestrator | Sonnet 4.5 | 500K in / 200K out | ~$4.50 |
| Planning (4 parallel) | DeepSeek R1 | 2M in / 800K out | ~$0.70 |
| Execution (4 sequential) | DeepSeek R1 | 3M in / 2M out | ~$1.50 |
| Review | Sonnet 4.5 | 1M in / 300K out | ~$7.50 |
| **Total** | | | **~$14/month** |

---

## Model-Specific Notes

### Claude Opus 4.5 / 4.6
- **67% cheaper than Opus 4.1** — now practical for regular use
- Opus 4.6 (Feb 2026) adds 1M context, adaptive thinking, agent teams
- Best for: Complex reasoning, catching edge cases, architectural decisions
- Avoid for: High-volume simple tasks (use Sonnet instead)

### Claude Sonnet 4.5
- **Best all-around coding model** per SWE-bench
- Fast, reliable, excellent instruction-following
- Best for: Daily coding work, execution, plan generation
- Default choice when uncertain

### Gemini 2.5 Pro / 3 Pro
- **1M-2M token context** — can hold entire codebases
- Strong multimodal (can analyze screenshots, diagrams)
- Best for: Large codebase analysis, Google ecosystem projects
- Caution: Some developers report inconsistent behavior week-to-week

### DeepSeek R1
- **95% cheaper than premium models**
- Open source — can self-host
- Strong Chain-of-Thought reasoning
- Best for: Backend, algorithms, cost-sensitive workloads
- Caution: 128K context limit, weaker on frontend/design

### GPT-5.2 / Codex
- Strong general capabilities
- Slower but thorough (good for "fire and forget" tasks)
- Best for: When you need OpenAI ecosystem specifically
- Alternative to Claude for teams already invested in OpenAI

---

## Recommendation for Your Situation

Given your constraints (3-5 hours/week, micro-sessions, cost-conscious freelancing):

### Start With: Hybrid Stack

1. **Orchestrator**: Claude Sonnet 4.5
   - Your projects (MARCO, future tools) are medium complexity
   - Sonnet handles decomposition well for 3-5 task features

2. **Planning**: Gemini 2.5 Pro
   - 75% cheaper than Sonnet
   - 1M context helps with understanding existing code
   - Fast parallel planning fits micro-sessions

3. **Execution**: Claude Sonnet 4.5 (important) / DeepSeek R1 (utilities)
   - Sonnet for client-facing code and complex features
   - DeepSeek for scripts, utilities, backend helpers

4. **Review**: Claude Sonnet 4.5
   - Good enough for MVP stage
   - Upgrade to Opus when shipping to paying clients

### Upgrade Path

When freelancing revenue starts:
- Move Orchestrator to Opus for complex client projects
- Move Review to Opus for production deployments
- Keep execution mixed (Sonnet + DeepSeek) for cost efficiency

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│                    SWPP MODEL SELECTION                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ORCHESTRATOR                                               │
│  ├─ Complex features → Claude Opus 4.5                      │
│  └─ Simple features → Claude Sonnet 4.5                     │
│                                                             │
│  PLANNING AGENTS (parallel)                                 │
│  ├─ Quality focus → Claude Sonnet 4.5                       │
│  └─ Cost focus → Gemini 2.5 Pro                             │
│                                                             │
│  EXECUTION AGENTS (sequential)                              │
│  ├─ Frontend/complex → Claude Sonnet 4.5                    │
│  └─ Backend/simple → DeepSeek R1                            │
│                                                             │
│  REVIEW AGENTS                                              │
│  ├─ Production code → Claude Opus 4.5                       │
│  └─ MVP/iteration → Claude Sonnet 4.5                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Sources

- SWE-bench Verified Leaderboard (Feb 2026)
- LMArena / LMSYS Chatbot Arena rankings
- JetBrains Developer Ecosystem Report 2025
- Anthropic Claude 4.5 release notes
- CodeRabbit Claude Sonnet 4.5 benchmark
- Faros AI "Best AI Models for Coding 2026"
- Artificial Analysis Intelligence Index v4.0

---

*Last Updated: February 2026*
