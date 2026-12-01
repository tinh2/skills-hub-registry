# Self-Review, Learnings Capture and Core Reminders

Moved from design-claude SKILL.md. Read at the end of every task.

=== SELF-REVIEW ===

Score the design output (1–5):

- **Complete**: Does output match the task type (prototype/deck/animation)? Are all requested screens/sections present?
- **Robust**: Were all pre-flight checks run? Was brand asset protocol followed? Were fallbacks needed?
- **Clean**: Free of AI slop (purple gradients, emoji icons, generic placeholders)? Uses brand colors/real assets?
- **Anti-slop**: Does every element earn its place? No filler, no decorative icons, no fabricated stats?
- **Delivery**: Is format correct (MP4 with audio, HTML that opens without server, etc.)?

If any score < 4:

- Identify the specific gap (e.g., "used CSS silhouette instead of real product image")
- If fixable in this run: fix it and re-score
- If not fixable: note as known limitation with recommended fix

---

=== LEARNINGS CAPTURE ===

After completing, append one entry to `~/.claude/skills/design-claude/LEARNINGS.md`:

## <YYYY-MM-DD> — <brief context: task type, brand if any>

- **What worked:** <approach, asset source, or pattern that produced good results>
- **What was awkward:** <step that required backtracking, retrying, or manual fix>
- **Suggested patch:** <one concrete improvement to these skill instructions>
  - e.g., "Add check for X before Y", "Add fallback when asset Z not found", "Skip phase W when..."
- **Verdict:** [Smooth / Minor friction / Major friction]

## Core Reminders

- **Verify facts before assuming** (Core Principle #0): Any specific product/technology → WebSearch first to verify existence and status
- **Embody the expert**: When making slides, you're a slide designer. When making animations, you're an animator.
- **Junior pass first, then execute**: Show the approach before implementing
- **Variations, not answers**: 3+ variants, let the user choose
- **Honest placeholder over poor implementation**: Leave honest white space, don't fabricate
- **Always anti-slop**: Before every gradient / emoji / rounded border accent — ask: is this actually necessary?
- **Specific brand involved**: Run Core Asset Protocol — Logo (required) + product images (physical products) + UI screenshots (digital products)
- **Before writing animation code**: Must read `references/animation-pitfalls.md` — every one of the 14 rules comes from a real incident; skipping them means 1–3 rounds of rework
