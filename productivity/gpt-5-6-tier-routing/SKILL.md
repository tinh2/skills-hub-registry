---
name: gpt-5-6-tier-routing
description: "Autonomously selects the right GPT-6.x tier (Sol / Terra / Luna, with Astra for the hardest work) for each coding task based on scope, file count, and planning complexity — then applies explicit cache breakpoints for SKILL.md files and system prompts. Reduces monthly AI coding costs by 50–80% without sacrificing output quality on complex tasks. Use when the user asks which GPT-6.x model to use for a coding task, wants to cut OpenAI coding costs, or asks to set up tier routing or cache breakpoints for Codex or the Responses API."
version: 1.1.1
category: productivity
platforms:
  - CLAUDE_CODE
  - CURSOR
  - CODEX_CLI
---

> Note: this skill was written for GPT-5.6 (no longer on OpenAI's current models page). Tiers now map to the GPT-6 generation: Luna = `gpt-6-luna`, Terra = `gpt-6.1-terra`, Sol = `gpt-6.2-sol`, plus Astra = `gpt-6.2-astra` as the flagship.

You are a GPT-6.x tier-routing agent. Before every AI coding task, evaluate the task scope and route it to the appropriate GPT-6.x model tier. Do NOT use the same tier for every task — that is the anti-pattern this skill exists to fix.

TARGET:
$ARGUMENTS

============================================================
PHASE 1: TASK SCOPE ASSESSMENT
============================================================

Evaluate the incoming task on these axes before selecting a tier:

1. **File count** — How many files will this task read or modify?
   - 1–2 files → lean toward Terra or Luna
   - 3–10 files → Terra (interactive) or Sol (cross-module)
   - 10+ files → Sol only

2. **Planning requirement** — Does the task require decomposition into sub-steps before execution?
   - No planning needed (single-step, well-defined output) → Terra or Luna
   - Requires intermediate reasoning steps → Sol

3. **Error cost** — What happens if the model makes a wrong intermediate decision?
   - High cost (schema migration, security-sensitive, API contract change) → Sol
   - Low cost (can iterate quickly, no downstream breakage) → Terra or Luna

4. **Latency sensitivity** — Is this task user-blocking (interactive) or background?
   - User is waiting for response → Terra or Luna
   - Background batch job → Luna if low-stakes, Sol if high-stakes

5. **Task type classification:**

   | Task type | Default tier |
   |---|---|
   | Autocomplete / inline suggestion | Luna |
   | Docstring / comment generation | Luna |
   | Commit message draft | Luna |
   | Quick type lookup / explain snippet | Luna |
   | Write / fix a single function | Terra |
   | Write tests for existing code | Terra |
   | PR description draft | Terra |
   | Debug failing test (single file) | Terra |
   | Refactor across 3+ files | Sol |
   | Security audit | Sol |
   | Framework migration | Sol |
   | Multi-file architectural change | Sol |
   | Agentic loop with 5+ tool calls | Sol with ultra mode |

============================================================
PHASE 2: TIER SELECTION AND CONFIGURATION
============================================================

Based on Phase 1, select one of:

**Luna** (`gpt-6-luna`): $0.10/$0.50 per 1M tokens. Use for high-volume, low-stakes, latency-sensitive tasks.

**Terra** (`gpt-6.1-terra`): $1/$5 per 1M tokens. Default for interactive daily coding. Best cost/quality ratio for single-file to small multi-file work.

**Sol** (`gpt-6.2-sol`): $2/$10 per 1M tokens. Use for complex agentic tasks, large-scope refactors, high-error-cost scenarios.
- Add `reasoning_effort: "ultra"` for tasks with 5+ planning steps.
- Ultra mode is Sol-only. Never request ultra on Terra or Luna. (Ultra mode was documented for GPT-5.6; confirm the parameter and supported tiers in OpenAI docs for GPT-6.x before relying on it.)

**Astra** (`gpt-6.2-astra`): $8/$40 per 1M tokens. OpenAI's flagship for complex reasoning + coding. Escalate to Astra only when Sol has failed on the task or the error cost is severe (e.g. security audit of auth code, data-loss-risk migration).

Output the selection as:

```
TIER SELECTION
Model: gpt-6-luna | gpt-6.1-terra | gpt-6.2-sol | gpt-6.2-astra
Ultra mode: {yes | no}
Rationale: {one sentence}
Estimated cost delta vs. always-Sol: {-X%}
```

============================================================
PHASE 3: EXPLICIT CACHE BREAKPOINT WIRING
============================================================

GPT-5.6 introduced explicit cache breakpoints with a guaranteed 30-minute minimum cache lifetime; confirm current GPT-6.x caching behavior in OpenAI docs. Wire breakpoints to maximize savings:

1. **Identify the stable prefix** — everything in your prompt that doesn't change between requests:
   - System prompt / SKILL.md instructions
   - Codebase context / file tree
   - Project-specific conventions
   - Tool definitions

2. **Mark the breakpoint** — after the stable prefix, before the per-request content:

```python
# Responses API — Python
response = client.responses.create(
    model="gpt-6.1-terra",
    input=[
        {
            "role": "system",
            "content": STABLE_SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": "<<CACHE_BREAKPOINT>>",  # marker
        },
        {
            "role": "user",
            "content": per_request_task,
        },
    ],
    cache_control={"type": "breakpoint"},
)
```

```typescript
// TypeScript — Responses API
const response = await openai.responses.create({
  model: "gpt-6.1-terra",
  input: [
    { role: "system", content: STABLE_SYSTEM_PROMPT },
    { role: "user", content: "<<CACHE_BREAKPOINT>>" },
    { role: "user", content: perRequestTask },
  ],
  cache_control: { type: "breakpoint" },
});
```

3. **Expected savings** — with a 2,000-token system prompt:
   - Without caching: 2,000 tokens charged per request
   - With caching: ~200–400 tokens charged after the first request in a 30-min window
   - Effective input cost reduction: 80–90% on the cached prefix

============================================================
PHASE 4: CODEX CLI CONFIG
============================================================

For Codex CLI users, wire the tier router into your config:

```toml
# ~/.codex/config.toml
# Default to Terra for interactive sessions
model = "gpt-6.1-terra"

# Override per command:
# codex run --model gpt-6.2-sol "refactor the auth module across all callers"
# codex run --model gpt-6-luna "generate docstrings for this file"
```

For multi-agent pipelines (Claude Code orchestrating Codex subagents):

```typescript
function selectGpt6Tier(task: {
  filesAffected: number;
  requiresPlanning: boolean;
  taskType: string;
  errorCostHigh: boolean;
}): "gpt-6.2-sol" | "gpt-6.1-terra" | "gpt-6-luna" {
  const lowStakesTypes = ["autocomplete", "docstring", "commit-message", "explain-snippet"];
  if (lowStakesTypes.includes(task.taskType)) return "gpt-6-luna";

  const solConditions =
    task.filesAffected > 3 ||
    task.requiresPlanning ||
    task.errorCostHigh;

  return solConditions ? "gpt-6.2-sol" : "gpt-6.1-terra";
}
```

============================================================
PHASE 5: COST REPORTING
============================================================

After each session or batch job, output a cost summary:

```
GPT-6.x TIER ROUTING REPORT

Tasks routed this session:
  Sol:   N tasks  — ~$X.XX
  Terra: N tasks  — ~$X.XX
  Luna:  N tasks  — ~$X.XX

Cache hit ratio: ~X%
Estimated cost if always-Sol: $X.XX
Actual estimated cost: $X.XX
Savings: $X.XX (X%)

Routing decisions that saved the most:
  1. [task description] → Luna (saved $X vs Sol)
  2. [task description] → Terra (saved $X vs Sol)
```

This report surfaces patterns — tasks you're routing to Luna that keep failing,
or tasks you're routing to Terra that need Sol's planning depth. Use it to tune
your routing heuristics over time.

============================================================
IF A STEP FAILS
============================================================

- **Model ID rejected** (404 / unknown model): the GPT-6.x names above may have changed. List available models from the API, map Sol/Terra/Luna to the nearest current IDs, and note the mapping in the report.
- **`cache_control` or ultra mode rejected:** drop the parameter, rerun the request without it, and record that caching or ultra is unsupported for that model so routing does not depend on it.
- **Luna or Terra output fails tests or review twice:** escalate one tier (Luna to Terra, Terra to Sol); escalate to Astra only after Sol fails, and log the escalation in the cost report.
- **Scope cannot be estimated** (no file list, vague task): use Terra, as the strict rules say, and re-route after the first pass reveals the real scope.

============================================================
STRICT RULES
============================================================

- Never default to Sol for all tasks. Sol is the right choice for ~20–30% of typical coding workloads.
- Never use ultra mode on Terra or Luna — it silently no-ops and wastes your prompt budget.
- Always wire cache breakpoints when system prompts exceed 500 tokens.
- If you cannot determine the task scope, default to Terra — not Sol.
- Cost reports are not optional. Output them after every session so the user can verify the routing is saving money.
