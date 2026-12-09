---
name: scrub-ai-history
description: "Find and redact API keys you pasted into AI coding tools. Claude Code, Codex CLI, Gemini CLI and your shell keep every prompt and transcript in plain text on disk, so a key you pasted once ('save this api key...') sits there for good. Scans prompt history, session transcripts and shell history, shows candidates masked for review, redacts exact values without corrupting the JSON, verifies none remain, and lists what to rotate. Triggers: 'scrub my AI history', 'did I paste secrets into Claude', 'remove API keys from history', 'leaked keys in transcripts', 'clean secrets from ~/.claude'."
version: "1.0.1"
category: security
platforms:
  - CLAUDE_CODE
  - CODEX_CLI
  - GEMINI_CLI
---

# Scrub AI history

People paste API keys straight into AI coding tools ("here is the key, save it in the vault"). The tools keep every prompt, and every transcript that echoes it, in plain text under your home folder. This skill finds those keys and removes them safely.

Redaction is cleanup, not a fix. **Every key you find must be rotated at its provider.**

## What it covers

| Tool | Files |
| --- | --- |
| Claude Code | `~/.claude/history.jsonl` (prompts), `~/.claude/projects/**` (transcripts), file history, sessions |
| Codex CLI | `~/.codex/history.jsonl`, `~/.codex/sessions/**` |
| Gemini CLI, Aider, Continue, Cline | `~/.gemini`, `~/.aider`, `~/.continue`, `~/.cline` |
| Shell | `~/.zsh_history`, `~/.bash_history`, fish history |

Add any other file or folder with `scan --root PATH`. Plugin and skill folders, `node_modules` and `.git` are skipped.

## How it decides what is a secret

1. **Typed keys everywhere:** AWS, GitHub, npm, Stripe live, Anthropic, OpenAI, Slack, Google, Hugging Face, Linear, Sentry, PostHog, Supabase, GitLab and private key blocks. Each is matched by its real format, and placeholders and doc examples are dropped.
2. **Unlabelled pastes, in prompt and shell history only:** a long mixed token in a prompt that talks about keys ("api key", "secret", "token", "vault", "secrets manager"). These are things a person pasted. Transcripts are not searched this way because they are full of hashes and ids.

A generic scanner such as `gitleaks dir ~/.claude` is not a substitute. On one real workstation it reported 110,909 findings, and 110,419 of them were the noisy generic rule.

## Steps

Run the script with `python3 <this skill's folder>/scripts/scrub.py`. It needs only Python 3.9+, with no installs.

1. **Close other AI coding sessions** if you can. They append to the same files while the scrub runs.
2. **Scan:** `scrub.py scan`. This takes a few minutes for several GB of transcripts. It prints a numbered list with values **masked** (`npm_Y5…HNM (40)`) and, for pastes, the words just before them. The real values are saved to a private 0600 file for the next steps.
3. **Review the list with the user.** Mark false positives: public tokens (analytics beacons), test fixtures, ids that only look random. Never print a full value. Refer to candidates by number and masked form.
4. **Dry run:** `scrub.py redact --exclude 4,9`. This reports how many occurrences in how many files would change.
5. **Apply:** `scrub.py redact --apply --exclude 4,9`. Each value becomes `[REDACTED:<kind>]`. Files are rewritten atomically with their permissions kept. A `.jsonl` or `.json` file is only saved if it still parses. A match that starts with the letter of a JSON escape (the `n` of `\n`) keeps the escape intact.
6. **Verify:** `scrub.py verify`. This exits 0 only when none of the applied values remain anywhere it scanned.
7. **Delete the saved values:** `scrub.py clean`.
8. **Rotation list:** give the user one checklist line per key type (provider plus masked prefix, never the value) with where to rotate it. Offer to put it in their reminders or task tool.

## Rules for the agent

- Never echo, log or paste a full secret value, including in summaries, commit messages or tool arguments. Use the masked form.
- Never commit the candidate file or copy it anywhere. Run `clean` at the end, even after a failure.
- Do not "fix" a file that the redaction would break. Report it, and the user can edit it by hand.
- Redaction can't reach copies outside the scanned files: cloud chat history, synced backups, Time Machine. Say so, and repeat that rotation is the real fix.

## Prevent it next time

- Store keys with a command, not a chat: `security add-generic-password`, `op item create`, `aws secretsmanager create-secret`, or a local vault. Have the agent read them at run time.
- If you must hand a key to an agent, put it in an environment variable or a gitignored file and refer to it by name.
- Run this skill once a month, or after any session where you pasted a credential.
