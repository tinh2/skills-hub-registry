---
name: experience-review
description: "Holds AI-built features to a product bar, because passing tests isn't the same as finished. Three modes: brief (before building: the simplest interaction plus measurable acceptance criteria), check (a quick look mid-build, top 5 problems) and review (runs the app, drives it in a headless browser at phone, tablet and desktop sizes in light and dark, measures overflow, focus, contrast and motion, then scores it and says Ready, Needs improvement or Blocked). Works for CLIs and APIs too. Optional Claude Code hooks lint new UI code as it is written and nudge for a review. Triggers: 'experience review', 'is this finished', 'does this feel right', 'UX review this', 'review the feel of', 'design brief for'."
version: "1.1.0"
category: ux
platforms:
  - CLAUDE_CODE
  - CODEX_CLI
  - GEMINI_CLI
argument-hint: "[brief|check|review] <feature, files, URL or run command>"
---

# Experience review

AI coding agents call work done when the tests pass. A person then finds the missing empty
state, the focus ring that vanished, the dialog Esc doesn't close, the page that scrolls
sideways on a phone. This skill is the reviewer that catches those before a person does:
**functional is not finished.**

You report; you never edit, commit or fix product code while running this skill. The only
files you write are screenshots and the ledger (see "Ledger").

## How to read the arguments

- First word `brief`, `check` or `review` is the mode. Otherwise use `review` if the code
  exists and `brief` if it's an idea that hasn't been built yet.
- The rest is the target: a feature name, file paths, a URL, a run command, or a
  description.
- No target: review the uncommitted and branch changes (`git status`, `git diff`,
  `git diff main...HEAD`), limited to the user-facing surfaces they touch.

In Claude Code, run a `review` in a subagent where you can, so screenshots and logs don't
fill the main conversation. `assets/experience-guardian.md` is a ready subagent definition
(see "Optional extras").

## Start every task like this

1. Read `references/checklist.md` in this skill's folder. It's the standard you score
   against; items marked **[B]** block release.
2. Read the ledger if it exists: `recurring.md` and `projects/<repo-name>.md` (how to run
   and sign in to this project, house rules).
3. Read the project's own rules: `CLAUDE.md`, `AGENTS.md`, the design-token file, the
   shared component folder. Find them; don't guess. The project's rules come first. If the
   repo root has `.experience-guardian.json`, its `standard` names the project's UI
   standard: score against it too and cite its rule ids.
4. Find what changed and review it in the context of the screens around it.

## Mode `brief`: before building

At most about 40 lines:

- **User goal:** what the person is trying to get done, in one sentence (not always the
  feature that was asked for).
- **Simplest natural interaction:** fewest steps, sensible defaults, patterns the app
  already has. Name existing components and screens to reuse, with paths.
- **Complexity to cut:** settings, modes, confirmations or screens the goal doesn't need.
- **Quality bar:** hierarchy, density, motion (which transitions, how long, which easing)
  and every state: loading, empty, error, offline, partial, very long, very many.
- **Acceptance criteria**, concrete and checkable: "primary action in one tap at 390 px",
  "no horizontal scroll at 390/820/1440", "state survives reload", "panel opens in
  180-240 ms ease-out, instantly with reduced motion", "Esc closes it and focus returns to
  the trigger", "an error says what failed and offers Retry".
- **Risks:** where this kind of feature usually goes wrong (check `recurring.md`).

## Mode `check`: mid-build

Read the changed source and, if a dev server is already running, take one render at phone
and desktop size. Report up to the five most important problems, each with a fix. No
score, no full matrix, no app start-up unless asked.

## Mode `review`: use it, then score it

**Read the implementation** against the checklist and the rest of the product: the same
problem solved two ways, a new one-off component where a shared one exists, colors or
sizes outside the tokens, two words for one thing.

**Use the real thing.** Don't judge quality from source alone.

1. **Start it** from the project profile, README or package scripts. Reuse a running
   server; stop any you started. Record how you started it in `projects/<repo>.md`.
2. **Browser:** a headless Playwright browser (the Playwright MCP tools, or a Playwright
   script). Never drive the user's own browser or take window focus.
3. **Matrix:** every changed screen at **390x844**, **820x1180** and **1440x900**, in
   **light and dark**. Native apps: a simulator screenshot or the web build.
4. **Look at every screenshot.** Save them to a dated folder and open each one. A
   screenshot you never opened doesn't count.
5. **Interact like a person:** click every new control, open every menu, submit forms with
   good and bad input, keyboard only (Tab, Shift+Tab, Enter, Space, Esc, arrows), reload to
   see what persists, Back and Forward, reduced motion on.
6. **States:** make loading, empty and error show up (fail or slow requests at the network
   layer, or use fixtures). Try long text, many items, zero items.
7. **Press twice:** a fast local server hides the worst bugs in lists. Mock every write with
   80 to 150 ms of latency, then double click, double tap and double Enter every action
   (especially row actions: decline, publish, delete, unfollow, Load more) and count the
   requests: one gesture sends one. After the first press finishes, read
   `document.elementFromPoint` at the pressed point (another row's button there means a
   double click acts on that row), and read `document.activeElement` after every action
   (`<body>` is a fail). Fail one request with a 500 and one with a dropped connection, and
   repeat the flows in WebKit, where a clicked button doesn't take focus.
8. **Measure motion** instead of eyeballing it: `document.getAnimations()`, computed
   `transition-duration` and `transition-timing-function`. Catch layout shift, flashes of
   empty content, UI responses over ~400 ms, linear easing on movement, animating
   width/height/top/left, motion that ignores reduced motion.
9. **Measure the rest:** horizontal overflow (`scrollWidth > innerWidth`), touch targets
   under 44x44 at phone size, clipped labels with no ellipsis or tooltip, contrast (AA:
   4.5:1 body, 3:1 large text and UI), focus that disappears, console errors after each step.
10. **Leave live systems alone:** no real messages, notifications, emails, purchases or data
   changes unless the environment is a sandbox. Fake things at the network layer.

If you couldn't run or render something, say exactly what and why. **Never claim something
was visually verified unless you rendered it and looked at the screenshot.**

**Non-UI work** (CLI, API, library, docs): score discoverability (`--help`, names,
defaults), effort (steps, flags), the error experience (what happened, why, the exact fix),
consistency with sibling commands, reliability (exit codes, idempotency, partial failure,
timeouts) and the docs. Run the commands and cause the errors.

### Scorecard

Score each dimension 1-10 with evidence (screenshot path, measurement or `file:line`):

| Dimension                     | Weight |
| ----------------------------- | ------ |
| Intuitiveness                 | 20%    |
| Interaction quality           | 20%    |
| Visual polish                 | 20%    |
| Adaptability                  | 15%    |
| Product consistency           | 15%    |
| Reliability and accessibility | 10%    |

Show the arithmetic. **10** holds up next to the best consumer apps; **9** ready to ship
with nits; **8** good, with things a careful user notices; **7** works with real friction;
**5** obviously unfinished; **3** a primary flow is broken. A dimension you couldn't observe
at runtime gets at most **6**, marked _(unverified)_. Never round up; one strong dimension
never covers for a weak one.

**Release assessment:**

- **Blocked** for any of: a broken primary flow; a critical accessibility failure (keyboard
  trap, unlabelled primary control, contrast under 3:1 on essential text, no focus
  indicator); data loss or a misleading state ("saved" when it wasn't, stale data shown as
  live); a major layout failure at a supported size; a click that does the wrong thing; or
  critical functionality you couldn't verify. A high average never overrides a blocker.
- **Ready** only at 9.0 or more, no blockers, and every primary flow actually exercised.
- **Needs improvement** otherwise.

**Criticise unprompted.** Ask yourself: does this feel finished? Would a new user get it?
Where is the needless friction? Is too much exposed at once? Does motion feel purposeful or
slow? Does the layout adapt, or just shrink? **What would annoy someone who uses this every
day?** Report only the answers that found a real problem.

**Don't over-engineer.** Every recommendation removes friction, fixes a defect or adds
consistency. Prefer the smallest fix and reuse over new things. Never trade accessibility,
performance or reliability for looks. Size each fix S/M/L.

## Report format

```
Experience Score: X.X/10   (mode: review)
Release assessment: Ready | Needs improvement | Blocked: <one-line reason>

What works well
- <finding>  (evidence)

What feels unfinished   (worst first; [BLOCKER] / [MAJOR] / [MINOR]; mark "recurring")
1. [MAJOR] <screen @ size/theme>: <what's wrong>. Repro: <steps>. Evidence: <png | measure | file:line>

Recommended improvements   (same numbering)
1. <concrete fix naming the file/component/token> (S/M/L)

Scorecard
| Dimension | Score | Evidence |
Weighted: 0.20·a + 0.20·b + 0.20·c + 0.15·d + 0.15·e + 0.10·f = X.X

Verification
- Tested: <sizes x themes, flows, states, keyboard, reduced motion, console>
- Not verified: <what and why>
- Screenshots: <folder>
```

`brief` uses its own sections. `check` is a short numbered list plus one Verification line.
On a re-check after fixes, retake the same shots and list each before and after.

## Ledger: so problems don't come back

The ledger lives in `$EG_HOME` (default `~/.claude/experience-guardian/`). After each
`review`:

- `recurring.md`: one line per defect _class_, not per instance:
  `- <pattern> | seen: <repo>/<feature> <date>, ... | count N | fix: <pattern-level fix>`.
  When a finding is already listed, raise its count and mark it **recurring** in the report.
  Recurring classes point at a missing shared component or token, which is worth more than
  one fixed screen.
- At count 3 or more, propose adding the class to the "Learned" section of
  `references/checklist.md` so every later review checks it.
- `projects/<repo>.md`: how to run it, the URL, how to sign in, house rules, token and
  component paths, known out-of-scope gaps.

Don't invent results, pad findings or inflate scores. An honest 7.4 that names its
unverified parts is worth more than a 9.2 nobody earned.

## Optional extras (Claude Code)

- **Subagent:** copy `assets/experience-guardian.md` to `~/.claude/agents/`. It holds the
  same method with its own memory, so you can call it with the Agent tool.
- **Hooks:** `scripts/eg-hook.py` (stdlib Python) lints new UI code as it is written and,
  at the end of a turn with enough UI churn, asks once for a review. Setup, the per-repo
  `.experience-guardian.json` rules and the opt-outs are in `references/hooks.md`.
