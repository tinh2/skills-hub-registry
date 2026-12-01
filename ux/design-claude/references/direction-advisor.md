# Design Direction Advisor (Fallback Mode)

Moved from design-claude SKILL.md. Read when SKILL.md points here.

**When to trigger**:

- Vague requests ("make something nice", "design this for me", "make an XX" with no specific reference)
- User explicitly wants style recommendations, multiple directions, or philosophy selection
- Project and brand have zero design context (no design system, no references found)
- User says "I don't know what style I want"

**When to skip**:

- User provided clear style reference (Figma / screenshots / brand guidelines) → go straight to Core Philosophy #1 main flow
- User stated clear intent ("make an Apple Silicon launch animation style") → go straight to Junior Designer flow
- Small fixes or clear tool tasks ("convert this HTML to PDF") → skip

### Full Flow (8 Phases, Execute in Order)

**Phase 1 · Deep Need Understanding**
Ask (max 3 questions): target audience / core message / emotional tone / output format. Skip if already clear.

**Phase 2 · Consultant Restatement** (100–200 words)
Restate the essential need, audience, context, and emotional tone in your own words. End with: "Based on this understanding, I've prepared 3 design directions for you."

**Phase 3 · Recommend 3 Design Philosophies** (Must Be Differentiated)

Each direction must:

- **Include a designer/studio name** (e.g. "Kenya Hara-style Eastern Minimalism", not just "minimalism")
- 50–100 words explaining "why this designer fits your context"
- 3–4 signature visual characteristics + 3–5 tone keywords + optional representative works

**Differentiation rule (must follow)**: 3 directions must come from **3 different schools**, forming clear visual contrast:

| School                           | Visual Tone                               | Good As                            |
| -------------------------------- | ----------------------------------------- | ---------------------------------- |
| Information Architecture (01–04) | Rational, data-driven, restrained         | Safe/professional choice           |
| Motion Poetics (05–08)           | Dynamic, immersive, technical aesthetic   | Bold/avant-garde choice            |
| Minimalism (09–12)               | Order, white space, precision             | Safe/premium choice                |
| Experimental Avant-Garde (13–16) | Pioneering, generative art, visual impact | Bold/innovative choice             |
| Eastern Philosophy (17–20)       | Warm, poetic, contemplative               | Differentiating/distinctive choice |

❌ **Never recommend 2+ directions from the same school** — the user can't tell them apart.

Detailed 20-style library + AI prompt templates → `references/design-styles.md`

**Phase 4 · Show Pre-Made Showcase Gallery**

After recommending 3 directions, show reference examples for each before generating demos: real sites or products that use that direction (verified with WebSearch, linked, never invented). There is no bundled showcase gallery.

**Phase 5 · Generate 3 Visual Demos**

> Core idea: **seeing beats describing.** Don't make the user imagine from text — let them see directly.

Generate one demo per direction (parallel if subagents supported, serial otherwise):

- Use **real user content/theme** (not Lorem ipsum)
- Save HTML to `_temp/design-demos/demo-[style].html`
- Screenshot: `npx playwright screenshot file:///path.html out.png --viewport-size=1200,900`
- Show all 3 screenshots together when complete

**Phase 6 · User Choice**: Pick one to develop / mix ("A's colors + C's layout") / refine / start over → back to Phase 3

**Phase 7 · Generate AI Prompts**
Structure: `[design philosophy constraints] + [content description] + [technical parameters]`

- ✅ Use specific characteristics, not style names (write "Kenya Hara's white space + clay orange #C04A1A", not "minimalist")
- ✅ Include color HEX, proportions, spatial allocation, output specs
- ❌ Avoid aesthetic exclusion zones (see anti-AI slop section)

**Phase 8 · Enter Main Flow After Direction is Confirmed**
Direction confirmed → return to Core Philosophy + Workflow Junior Designer pass. Design context now exists; no more working from nothing.
