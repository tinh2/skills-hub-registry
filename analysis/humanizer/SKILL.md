---
name: humanizer
description: "Rewrite AI-drafted text so it reads like a person wrote it, and prove it: a bundled scanner counts the AI tells before and after and flags any fact the rewrite invented. Modes for blog posts, emails, marketing pages, docs and social posts. Triggers: humanize this, remove AI tells, sounds like ChatGPT, make it sound human, de-slop this email, unslop this copy."
version: "1.2.0"
category: analysis
platforms:
  - CLAUDE_CODE
  - CURSOR
  - CODEX_CLI
---

Rewrite the draft so a reader can't tell an AI wrote it. Rewrite it; don't summarize it or ask about tone. Infer the tone and the mode from the draft and where it will be read.

**Draft:** `$ARGUMENTS` (pasted text or a file path)

## 1. Measure the draft

Save the draft to a file if it isn't one, then run the bundled scanner:

```bash
python3 <this skill's folder>/scripts/tells.py draft.md --mode <general|email|marketing|docs|social>
```

The skill's folder is where this SKILL.md lives (for Claude Code usually `~/.claude/skills/humanizer/`). If `scripts/tells.py` is missing (some installers copy only SKILL.md), download it to a file from https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/analysis/humanizer/scripts/tells.py. With no Python available, check the lists in section 2 by hand.

The output lists every tell it found, the em-dash count and the sentence-length spread. Those are your edit targets.

## 2. Tells to remove

The scanner catches the phrase-level ones. Read for the structural ones yourself.

- **Throat-clearing and filler:** "In today's fast-paced world", "It's worth noting", "Let's dive in", "When it comes to", "In conclusion". Delete; don't replace.
- **Contrast framing:** "It's not just X, it's Y", "isn't merely X but Y". State Y.
- **Buzzwords:** leverage, seamless, robust, unlock, empower, elevate, delve, landscape, crucial, pivotal, foster, game-changer. Use the plain verb or the concrete thing.
- **Tricolons:** reflexive groups of three ("fast, scalable and reliable"). Keep a list of three only when there really are three things.
- **Em dashes:** at most one per 200 words. Use a full stop, comma or parentheses.
- **Uniform rhythm:** every sentence 15 to 25 words. Mix in short ones. Let one run long.
- **Bullet cadence:** prose forced into bullets with bold lead-ins. Turn it back into sentences unless the reader will scan it.
- **Hedging:** "it depends", "on the other hand", "both have merits". Commit to a recommendation and give the reason.
- **Stock cadences:** "X was nice. Y was the real win.", "isn't a badge of honor, it's a warning sign", "And that's okay.", "Here's why.", "Spoiler:". Swapping one cliché for another still reads as AI.
- **Assistant framing:** "Great question", "I hope this helps", "Feel free to reach out", any preamble before the rewrite.

## 3. Rewrite by mode

- **general (blog, essay, announcement):** open with the point, not the setup. One opinion the author would stand behind per ~500 words, consistent with what the draft already argues.
- **email:** the first line says why you're writing. Cut "I hope this finds you well", "just circling back", "I wanted to reach out". One ask, stated once, with a date if there is one. Usually shorter than the draft.
- **marketing (landing page, product copy, ads):** name who it's for and what changes for them. Replace "Get started today" with the actual action ("Install with one command", "Book a 15-minute demo"). Don't add claims the draft didn't make.
- **docs (README, guide, changelog):** drop "simply", "easily", "powerful". Put the command or the answer before the explanation. Keep every technical fact exactly.
- **social (LinkedIn, X, threads):** no "Here's what I learned", "Let that sink in", 🧵 or engagement-bait questions. One idea, a specific detail, stop.

Facts are fixed. Never invent numbers, names, quotes, customers, studies or personal anecdotes. Don't add mechanisms, explanations, thresholds or examples the draft doesn't contain, even when they'd be true and vivid: that is the most common way a good rewrite goes wrong. Don't strengthen claims either: "worth considering" stays a suggestion, not "we'd do it again". Don't quietly drop the draft's real claims (prices, social proof, benefits) while cutting filler. A vague claim with no source in the draft ("many teams", "studies show") gets cut or stays vague; it never becomes a made-up number. Keep the author's meaning and position.

## 4. Verify, then deliver

Save the rewrite and re-run the scanner against the original:

```bash
python3 <this skill's folder>/scripts/tells.py rewrite.md --against draft.md --mode <mode>
```

- `ADDED FACTS` must be empty. Each item there is a number, name or quote that isn't in the draft. Remove it, or keep it only if the user's message supplied it.
- Fix any `FAIL` check and re-run. Two passes is normal. Short texts (under about 8 sentences) skip the rhythm check.
- Then read the rewrite once as the intended reader. The scanner can't see a sentence that is tell-free but empty; cut those too.

Deliver the rewrite first, with no preamble. Then one line with the before and after numbers from the scanner, for example: `Tells 18 → 0 (19.6 → 0 per 100 words), em dashes 1 → 0, words 92 → 58, added facts: none.` If the user asked for the reasoning, list the main changes after that line.

## When not to rewrite

- Legal text, quotes, code and anything the user marked as fixed stay as they are.
- A text that already passes the scanner and reads naturally: say so and suggest a few line edits instead of rewriting it.
