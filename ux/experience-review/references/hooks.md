# Optional hooks (Claude Code)

`scripts/eg-hook.py` is stdlib Python 3.9+. It never fails loudly: any error exits 0 with no
output, so a bug in it can't break a session.

## What it does

1. **After each Write/Edit of a UI file, and after each Bash command that changed one**
   (`sed -i`, heredocs, codemods), it lints **only the newly written lines** of
   `.tsx .jsx .vue .svelte .astro .css .scss .html`, Flutter `lib/**.dart` and SwiftUI
   `.swift` files. It skips tests, builds, vendored and generated files. It flags:
   hardcoded colors outside token or theme files, `outline: none` with no `:focus-visible`,
   `transition: all`, motion slower than 600 ms, animation with no reduced-motion handling
   anywhere in the repo, font sizes under 12px, fixed widths of 480px or more, disabled
   zoom, `<img>` without alt, `onClick` on a div or span, native `alert`/`confirm`, and lorem
   or TODO in markup. Flutter: GestureDetector/InkWell with no Semantics, and
   AnimationController when the project never checks `disableAnimations`. Findings go back
   to Claude as context and never block.
2. **At the end of a turn**, it re-lints the uncommitted lines of every UI file the session
   touched and blocks **once** per distinct set of findings still there. Separately, if the
   session changed 30+ UI lines or 3+ UI files since the last review, it blocks **once** and
   asks Claude to run `/experience-review review` (or the `experience-guardian` subagent) or
   say in one line why it's skipping. Running either one resets the counter, so it never
   loops.

## Install

Copy this into `~/.claude/settings.json` under `"hooks"` (merge with any hooks you already
have). The path assumes the skill is installed at `~/.claude/skills/experience-review/`;
use an absolute path if your setup doesn't expand `~` in hook commands.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "timeout": 5,
            "command": "python3 -I ~/.claude/skills/experience-review/scripts/eg-hook.py post-edit"
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "timeout": 5,
            "command": "python3 -I ~/.claude/skills/experience-review/scripts/eg-hook.py post-bash"
          }
        ]
      },
      {
        "matcher": "Agent|Task|Skill|SendMessage",
        "hooks": [
          {
            "type": "command",
            "timeout": 5,
            "command": "python3 -I ~/.claude/skills/experience-review/scripts/eg-hook.py post-agent"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "timeout": 5,
            "command": "python3 -I ~/.claude/skills/experience-review/scripts/eg-hook.py stop"
          }
        ]
      }
    ]
  }
}
```

Hooks load when a session starts, so restart open sessions. Check it works with the tests:
`python3 -I ~/.claude/skills/experience-review/scripts/test_eg_hook.py`.

## Per-repo rules: `.experience-guardian.json`

A repo can carry its own UI standard and lint rules at its root:

```json
{
  "standard": "docs/UI_STANDARD.md",
  "paths": ["apps/web/src/"],
  "exclude": ["opengraph-image", ".test."],
  "cssHoverMedia": true,
  "rules": [
    {
      "id": "V1",
      "ext": [".tsx"],
      "pattern": "\\btext-white\\b",
      "message": "use a token",
      "allow": ["src/components/ui/"],
      "examples": {
        "bad": ["<p className=\"text-white\">"],
        "good": ["<p className=\"text-foreground\">"]
      }
    }
  ]
}
```

- The edit hooks run these rules on new code under `paths` (minus `exclude`) on top of the
  generic lint, citing rule ids. `allow` turns a rule off for matching paths;
  `unlessLine` skips a hit when the same line matches; `unlessNear` skips it when the 5
  lines around match. `cssHoverMedia` flags `:hover` rules outside `@media (hover: hover)`.
- `ui-audit-ignore: <ids> <reason>` on the line, or the line above, exempts only the ids it
  names; ids in `wildcardIgnoreIds` exempt the line from every rule.
- The first UI change in a repo with a `standard` injects a short digest of it (rule ids,
  titles, newest Changelog lines) once per agent, so the agent writes to the standard.
- Patterns are Python `re` and should also be valid JavaScript (no variable-width
  lookbehind), so a repo audit script in CI can share them. A broken pattern is skipped and
  logged.
- Hooks are fast feedback, not a gate: other tools and people don't run Claude hooks. Put
  the same rules in a pre-commit hook or CI step if you need a guarantee.

## Tuning and opt-out

- `EG_MIN_LINES` (default 30) and `EG_MIN_FILES` (default 3) set the review nudge threshold.
- `EG_OFF=1` turns everything off; a file named `.experience-guardian.off` at a repo root
  turns it off for that repo.
- Headless `claude -p` runs aren't nudged unless `EG_HEADLESS=1`; the lint still runs.
- `EG_HOME` (default `~/.claude/experience-guardian`) holds `hook.log` and per-session
  `state/` (pruned after 7 days), and is where the ledger lives.

## Limits

- The lint is regex over new code: it catches common slips, not design quality. The
  judgment comes from the review.
- Hooks can't start a review themselves. The Stop hook asks once, and Claude can decline
  with a reason.
- Visual checks need a running app and a headless browser. Without them the review marks
  those dimensions unverified instead of guessing.
