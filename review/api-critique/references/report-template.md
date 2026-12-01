# Report template

```markdown
# API Critique Report

## Executive Summary

[2-3 sentences — the single most important thing to fix and why it costs consumers]

## Scores (1-5 scale)

| Dimension           | Score | Weight | Weighted   |
| ------------------- | ----- | ------ | ---------- |
| Contract Clarity    | X/5   | 25%    | X.XX       |
| Consumer Ergonomics | X/5   | 25%    | X.XX       |
| Error Experience    | X/5   | 20%    | X.XX       |
| Evolvability        | X/5   | 15%    | X.XX       |
| Craft Quality       | X/5   | 15%    | X.XX       |
| **Composite**       |       |        | **X.XX/5** |

## Critical Issues (Fix These First)

1. [Issue]: `file:line` — [What's wrong] → [What to do instead] → [Consumer impact]

## High-Priority Improvements

## Medium-Priority Polish

## Strengths (What's Working Well)

## Contract Inventory Summary

- Endpoints: X (Y public, Z internal)
- Response envelopes: X distinct (recommendation: reduce to Y)
- Pagination styles: X distinct
- Error shapes: X distinct (target: 1)
- Unpaginated collection endpoints: X
- Endpoints without a response schema: X
- Endpoints without documentation: X
```
