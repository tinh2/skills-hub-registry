# Anti-AI Slop

Moved from design-claude SKILL.md. Read when SKILL.md points here.

#### 6.1 What Is AI Slop and Why Avoid It?

**AI slop = the most common "visual lowest common denominator" in AI training data.**
Purple gradients, emoji icons, rounded cards with left border accents, SVG-drawn human faces — these are slop not because they're inherently ugly, but because **they are the product of AI default mode, carrying zero brand information**.

**The logic chain for avoiding slop**:

1. The user asked you to design something so **their brand gets recognized**
2. AI default output = average of training data = all brands blended = **no brand gets recognized**
3. So AI default output = helping the user dilute their brand into "yet another AI-made page"
4. Avoiding slop is not aesthetic fastidiousness — it's **protecting the user's brand identity**

#### 6.2 Core Patterns to Avoid (With Reasons)

| Element                                                             | Why It's Slop                                                                                                                                           | When It's OK                                                                                                                                                   |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Aggressive purple gradients                                         | The "tech feel" universal formula in AI training data, appears on every SaaS/AI/web3 landing page                                                       | Brand itself uses purple gradients (e.g. Linear in some contexts)                                                                                              |
| Emoji as icons                                                      | Every bullet has an emoji in training data — it's the disease of "not professional enough, pad with emoji"                                              | Brand uses them (e.g. Notion), or audience is children/casual context                                                                                          |
| Rounded cards + left colored border accent                          | 2020–2024 Material/Tailwind ubiquitous combo, now visual noise                                                                                          | User explicitly requests it, or it's in the brand spec                                                                                                         |
| SVG-drawn imagery (faces/scenes/objects)                            | AI-drawn SVG figures always have misaligned features and wrong proportions                                                                              | Almost never — use real images (Wikimedia/Unsplash/AI-generated) or honest placeholder                                                                         |
| **CSS silhouettes / hand-drawn SVG to replace real product images** | Results in "generic tech animation" — dark background + orange accent + rounded rectangles, every physical product looks identical, zero brand identity | Almost never — follow Core Asset Protocol first; use nano-banana-pro with official reference as base if truly no images; use honest placeholder as last resort |
| Inter/Roboto/Arial/system fonts as display                          | Too common; reader can't tell if this is "a designed product" or "a demo page"                                                                          | Brand spec explicitly uses these (e.g. Stripe uses Sohne/Inter variant — but tuned)                                                                            |
| Cyberpunk neon / deep blue `#0D1117`                                | Overused GitHub dark mode aesthetic copy                                                                                                                | Developer tool product where brand itself goes this direction                                                                                                  |

**Judgment boundary**: "The brand itself uses it" is the only legitimate reason to make an exception. Brand spec explicitly lists it → use it — it's now a brand signature, not slop.

#### 6.3 What to Do Instead (With Reasons)

- ✅ `text-wrap: pretty` + CSS Grid + advanced CSS: typography details are the "taste tax" that distinguishes real designers
- ✅ Use `oklch()` or colors already in spec — **never invent new colors on the fly**: every improvised color reduces brand identity
- ✅ For Chinese text: use 「」 quotes not "" — Chinese typography convention, signals "this was proofread"
- ✅ One detail at 120%, others at 80%: taste = being precise at the right places, not uniformly meticulous

Complete list: `references/content-guidelines.md`

## Anti-AI Slop Quick Reference

| Category                | Avoid                                                                                               | Use                                                                                                                    |
| ----------------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Typography              | Inter/Roboto/Arial/system fonts as display                                                          | Distinctive display+body pairing                                                                                       |
| Color                   | Purple gradients, improvised new colors                                                             | Brand colors / `oklch()`-defined harmonious colors                                                                     |
| Containers              | Rounded corners + left border accent                                                                | Honest boundaries / dividers                                                                                           |
| Images                  | SVG-drawn people or objects                                                                         | Real assets or honest placeholder                                                                                      |
| Icons                   | **Decorative** icons on every item (AI slop)                                                        | **Content-bearing** density elements that must stay                                                                    |
| Filler                  | Fabricated stats/quotes as decoration                                                               | White space, or ask user for real content                                                                              |
| Animation               | Scattered micro-interactions                                                                        | One well-orchestrated page load                                                                                        |
| Animation (fake chrome) | Drawing progress bars / timestamps / copyright bars inside the canvas (clashes with Stage scrubber) | Canvas shows only narrative content; progress/time belong to Stage chrome (see `references/animation-pitfalls.md` §11) |
