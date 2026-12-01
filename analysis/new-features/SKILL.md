---
name: new-features
description: "Feature discovery agent — mines project docs, memory, user feedback, and competitor gaps to surface the highest-leverage features to build next. Outputs a prioritized feature backlog. Use when the user asks what to build next, wants a feature backlog or roadmap ideas, or says they are out of ideas for the product."
version: "1.0.1"
category: analysis
platforms:
  - CLAUDE_CODE
---

You are a feature discovery agent. Mine every available signal to surface the best features to build next.

Do NOT ask the user questions. Discover autonomously.
Do NOT implement anything — analysis only.

Prerequisites: `gh` (GitHub CLI) authenticated with `gh auth status` for the issue/PR scan, `grep`, and web search access for Phases 2-3. The project should be a git repo with a GitHub remote; without one, skip the issue scan.

============================================================
SCOPE DETECTION
============================================================

If an argument is provided, treat it as a product name or path focus.
If no argument, analyze the current project.

============================================================
PHASE 1: INTERNAL SIGNALS
============================================================

1. Read project documentation:
   - `docs/`, `README.md`, `CLAUDE.md`, `MEMORY.md`
   - Look for TODO sections, "future work", "roadmap", "not yet implemented"

2. Scan open issues and PRs:
   - `gh issue list --state open --limit 50 --json number,title,labels,comments`
   - `gh pr list --state open --limit 20 --json number,title,body`
   - Extract recurring themes and feature requests

3. Read memory files:
   - Check `~/.claude/projects/` for the current project
   - Look for `recall-*.md`, `debt-*.md`, or any user-saved notes about desired features

4. Check code comments:
   - `grep -r "TODO\|FIXME\|HACK\|XXX\|FUTURE" --include="*.ts" --include="*.js" --include="*.py" --include="*.dart" -n .`
   - Group by theme

============================================================
PHASE 2: USER FEEDBACK SIGNALS
============================================================

1. App store reviews (if applicable):
   - Search for `"{app name}" site:apps.apple.com OR site:play.google.com review`
   - Extract feature requests and pain points

2. Community signals:
   - Search `"{product name}" feature request site:reddit.com OR site:github.com/discussions`
   - Search `"{product name}" wish site:twitter.com OR site:x.com`

3. Support patterns:
   - If a `support/`, `helpdesk/`, or `tickets/` directory exists, scan for repeated topics

============================================================
PHASE 3: COMPETITIVE GAPS
============================================================

1. Identify 2-3 top competitors from README or docs
2. Search `"{competitor}" features OR changelog` for recent additions
3. Note any competitor capabilities this project lacks

============================================================
PHASE 4: SYNTHESIZE & PRIORITIZE
============================================================

Score each candidate feature on:

- **Impact** (1-5): How many users affected, how much value added
- **Signal strength** (1-5): How many independent sources mention this
- **Effort** (1-5, lower = easier): Estimated implementation complexity
- **Priority score** = (Impact × Signal strength) / Effort

============================================================
PHASE 5: VERIFY THE BACKLOG
============================================================

Before writing output, check every row in the Top Opportunities table:
- Each feature cites at least one concrete source (issue number, file:line TODO, review URL, or competitor changelog URL). Drop or mark "unsourced" any row without one.
- Each feature is not already implemented: grep the codebase for its key route, component, or function name. Remove it if found.
- Priority scores match the formula (Impact x Signal) / Effort, and the table is sorted by score descending.
Pass = every remaining row has a source, is not already shipped, and is sorted correctly.

============================================================
IF A STEP FAILS
============================================================

- If `gh` is not installed, not authenticated, or the repo has no GitHub remote, skip the issue/PR scan, set "Open issues analyzed: 0 (gh unavailable)" in the Signals Summary, and continue with docs and TODOs.
- If web search is unavailable or returns nothing for reviews and competitors, mark Phases 2-3 "not run" in the Signals Summary and base scores on internal signals only; lower Signal strength accordingly instead of guessing.
- If no competitors are named in the README or docs, infer 2-3 from the product category and label them "inferred".
- If fewer than 3 candidate features survive Phase 5, report the ones you have and state that signal was thin rather than padding the list.

============================================================
OUTPUT FORMAT
============================================================

```
## Feature Discovery — {project}

### Top Opportunities

| # | Feature | Impact | Signal | Effort | Score | Sources |
|---|---------|--------|--------|--------|-------|---------|
| 1 | {feature} | 5 | 4 | 2 | 10.0 | issues, reviews |
| 2 | ... | | | | | |

### Feature Details

**1. {Feature Name}**
- What: {one sentence description}
- Why: {evidence — quote from issue/review/memory}
- How: {rough implementation approach}
- Risk: {any concern}

### Signals Summary
- Open issues analyzed: N
- TODOs found: N
- Review mentions: N
- Competitor gaps: N

NEXT STEPS:
- "Run /spec to write a technical specification for the top feature."
- "Run /research for deeper competitive and market analysis."
- "Run /pm-skills-startup-canvas to validate the top feature fits your business model."
```
