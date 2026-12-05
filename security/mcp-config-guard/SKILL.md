---
name: mcp-config-guard
description: Audit repository MCP client configurations and AI agent instruction files for hardcoded secrets, unpinned packages, insecure HTTP endpoints, missing timeouts, and prompt-injection patterns using CraftCamp1/mcp-config-guard.
version: "1.1.0"
category: security
platforms:
  - CLAUDE_CODE
  - CODEX_CLI
  - CURSOR
---

# MCP Config Guard

Read-only static security and reliability audit for Model Context Protocol (MCP) client configurations (`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`, `claude_desktop_config.json`, `mcp.yaml`) and AI agent instruction files (`AGENTS.md`, `.cursorrules`) using the zero-dependency MIT-licensed `CraftCamp1/mcp-config-guard` scanner (`v1.1.0`, 16 rules `MCP001`-`MCP016`).

## Data Flow and Safety Boundaries

- **What leaves your machine:** Nothing during scanning. Fetching the scanner clones the public `CraftCamp1/mcp-config-guard` GitHub repository at the pinned commit SHA `b6780c9937c03cb5474fcf143fba3348a9140179` (`v1.1.0`) into an ephemeral `mktemp -d` directory. The scanner runs 100% locally in Node.js with zero runtime dependencies and zero network calls or telemetry.
- **File modifications:** Off by default. Never pass `--fix`, and never rewrite an existing working MCP server URL, credential name, or provider configuration without explicit user approval.
- **Secrets handling:** Never echo full secret values found in config files into summaries, issues, or PR comments. Report only file path, line/key, rule ID, and remediation step.
- **Reversibility:** Running inside a subshell with `trap 'rm -rf -- "$GUARD_DIR"' EXIT` leaves no global packages, no `~/.claude` edits, and no leftover temp directories. To uninstall this skill, delete `mcp-config-guard/` from your skills directory.

## When to Use

- Before committing or sharing a repository that includes MCP server configurations or AI agent instruction files.
- During security reviews of third-party MCP servers or agent skill repositories.
- When setting up GitHub Actions CI checks and SARIF 2.1.0 Code Scanning alerts for MCP config hygiene.

## Phase 1: Run a Read-Only Audit

Run the pinned commit SHA from the repository root in an isolated subshell so repeat audits never reuse stale files and failures abort before executing Node:

```bash
(
  GUARD_DIR="$(mktemp -d)" && \
  trap 'rm -rf -- "$GUARD_DIR"' EXIT && \
  git init -q "$GUARD_DIR" && \
  git -C "$GUARD_DIR" fetch --depth 1 https://github.com/CraftCamp1/mcp-config-guard.git b6780c9937c03cb5474fcf143fba3348a9140179 && \
  git -C "$GUARD_DIR" checkout -q FETCH_HEAD && \
  node "$GUARD_DIR/dist/cli.js" . --format text
)
```

For machine-readable JSON or local SARIF 2.1.0 export, replace `--format text` with `--format json` or `--format sarif --output mcp-guard.sarif`.

### Exit Code and Failure Mode Handling

- **Exit 0:** Zero findings at or above `--fail-on` threshold (default: `error`).
- **Exit 1:** One or more findings met `--fail-on` (`error`, or `error|warning` when `--fail-on warning`). Parse every reported file path and rule ID; do not silence findings with `--disable` unless the user explicitly approves a documented exception.
- **Non-zero before Node runs:** Network/git fetch failure or missing `node` (>=18). Stop and report the exact stderr; do not fall back to an unpinned tag or unverified npm package name.

## Phase 2: Triage Findings by Rule Family (`MCP001`-`MCP016`)

Group findings by risk before proposing edits:

| Risk Class | What It Catches | Remediation Decision |
|---|---|---|
| Hardcoded credentials | API keys, bearer tokens, private keys in `env` or HTTP headers | **Manual only.** Replace with env-var/input placeholders (`${input:...}` or `process.env`) and tell the user to rotate exposed credentials. |
| Supply-chain drift | Unpinned `npx`/`uvx` commands without exact version pins | **Confirm with user.** Pin exact semver or immutable package versions after verifying the upstream package name. |
| Insecure transport | Non-loopback `http://` remote MCP endpoints | **Confirm with user.** Upgrade to `https://` only after verifying the remote host supports TLS; never silently repoint a working endpoint. |
| Execution & timeout safety | Missing server timeouts (`MCP004`) or unsafe shell interpolation | `MCP004` is safe for opt-in `--fix`; shell interpolation findings require manual review to eliminate shell expansion. |
| Prompt injection & hidden chars | Hidden Unicode (zero-width/bidi controls) or instruction-override patterns in agent rule files | **Manual only.** Inspect the exact line and remove untrusted directives or invisible characters. |

## Phase 3: Opt-In Auto-Fix (Explicit User Approval Required)

Only if the user explicitly asks to apply safe automated fixes (such as adding default timeouts for `MCP004`), run with `--fix`, immediately inspect `git diff`, and re-run the read-only scan:

```bash
(
  GUARD_DIR="$(mktemp -d)" && \
  trap 'rm -rf -- "$GUARD_DIR"' EXIT && \
  git init -q "$GUARD_DIR" && \
  git -C "$GUARD_DIR" fetch --depth 1 https://github.com/CraftCamp1/mcp-config-guard.git b6780c9937c03cb5474fcf143fba3348a9140179 && \
  git -C "$GUARD_DIR" checkout -q FETCH_HEAD && \
  node "$GUARD_DIR/dist/cli.js" . --fix
)
git diff
```

## Phase 4: Optional CI Enforcement via GitHub Actions

If the user asks for automated PR enforcement with GitHub Code Scanning, propose a workflow with every action pinned to a verified commit SHA:

```yaml
name: MCP Config Guard
on: [pull_request]
permissions:
  contents: read
  security-events: write
jobs:
  mcp-guard:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
      - uses: CraftCamp1/mcp-config-guard@b6780c9937c03cb5474fcf143fba3348a9140179 # v1.1.0
        with:
          path: '.'
          fail-on: 'error'
          sarif-file: 'mcp-guard.sarif'
      - if: always() && hashFiles('mcp-guard.sarif') != ''
        uses: github/codeql-action/upload-sarif@74c1aea9df7c0f02e9b7bfe4a8935abf2e5e3aa6 # v3
        with:
          sarif_file: 'mcp-guard.sarif'
```

## References

- Source repository (MIT): https://github.com/CraftCamp1/mcp-config-guard
- Pinned release `v1.1.0`: https://github.com/CraftCamp1/mcp-config-guard/releases/tag/v1.1.0
