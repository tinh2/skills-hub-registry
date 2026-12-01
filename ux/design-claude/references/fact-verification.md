# Core Principle #0 · Verify Facts Before Assuming

Moved from design-claude SKILL.md. Read when SKILL.md points here.

**Triggers (any one is sufficient)**:

- User mentions a product name you're uncertain about (e.g. "DJI Pocket 4", "Nano Banana Pro", "Gemini 3 Pro", any new SDK)
- Task involves release timelines, version numbers, or specs from 2024 onward
- You catch yourself thinking "I think this hasn't been released yet..." or "I believe the spec is..."
- User asks you to design materials for a specific product or company

**Hard process (run before clarifying questions)**:

1. `WebSearch` the product name + recency terms ("2026 latest", "launch date", "release", "specs")
2. Read 1–3 authoritative results. Confirm: **existence / release status / latest version / key specs**
3. Write facts into the project's `product-facts.md` — don't rely on memory
4. If results are unclear → ask the user rather than assume

**Real incident (2026-04-20)**:

- User: "Make a launch animation for DJI Pocket 4"
- Without search: assumed "Pocket 4 hasn't launched yet, let's do a concept demo"
- Reality: Pocket 4 launched 4 days earlier (2026-04-16) with official launch film and product renders
- Cost: built a generic concept silhouette animation → 1–2 hours of rework
- **Cost comparison: 10-second WebSearch << 2 hours of rework**

**This principle takes priority over asking clarifying questions** — if your factual premise is wrong, every question you ask is also wrong.

**Banned phrases** (if you find yourself about to say these, stop and search):

- ❌ "I think X hasn't launched yet"
- ❌ "X is currently at version N" (unverified assertion)
- ❌ "X might not exist"
- ❌ "As far as I know, X's spec is..."
- ✅ "Let me `WebSearch` X's current status"
- ✅ "According to authoritative sources, X is..."

**Relationship to Brand Asset Protocol**: This principle is the **prerequisite** — confirm the product exists and what it is before hunting for its logo/product images/brand colors. Never reverse the order.
