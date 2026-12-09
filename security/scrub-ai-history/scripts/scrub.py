#!/usr/bin/env python3
"""scrub-ai-history: find and redact API keys pasted into AI coding tool history.

Stdlib only. Commands:
  scan     find candidate secrets, save them (0600) and print them masked
  redact   replace the saved values everywhere (dry run unless --apply)
  verify   rescan for the saved values; exit 1 if any remain
  clean    delete the saved candidate file

The candidate file holds real secret values. `clean` deletes it; never commit or share it.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

HOME = Path(os.environ.get("SCRUB_HOME", Path.home()))
STATE = Path(os.environ.get("SCRUB_STATE", Path(tempfile.gettempdir()) / f"scrub-ai-history-{os.getuid()}"))
CANDIDATES = STATE / "candidates.json"
MAX_BYTES = 500_000_000
SKIP_DIRS = {"node_modules", ".git", "plugins", "skills", "venv", ".venv", "__pycache__"}
TEXT_EXT = {".jsonl", ".json", ".md", ".txt", ".log", ""}

# Prompt histories: every line is something a person typed or pasted.
PROMPT_FILES = [".claude/history.jsonl", ".codex/history.jsonl"]
SHELL_FILES = [".zsh_history", ".bash_history", ".local/share/fish/fish_history"]
TOOL_DIRS = [".claude", ".codex", ".gemini", ".aider", ".continue", ".cline"]

TYPED = [
    ("aws-access-key-id", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("github-token", r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    ("github-fine-grained", r"\bgithub_pat_[A-Za-z0-9_]{50,}\b"),
    ("npm-token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("stripe-live-key", r"\b[sr]k_live_[A-Za-z0-9]{20,}\b"),
    ("anthropic-key", r"\bsk-ant-(?:api|admin|oat|ort)\d\d-[A-Za-z0-9_\-]{40,}"),
    ("openai-key", r"\bsk-(?:proj|svcacct|admin)-[A-Za-z0-9_\-]{40,}|\bsk-[A-Za-z0-9]{40,}\b"),
    ("slack-token", r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    ("slack-webhook", r"https://hooks\.slack\.com/services/[A-Za-z0-9/]{20,}"),
    ("google-api-key", r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    ("google-oauth-secret", r"\bGOCSPX-[A-Za-z0-9_\-]{20,}"),
    ("huggingface-token", r"\bhf_[A-Za-z0-9]{30,}\b"),
    ("linear-key", r"\blin_api_[A-Za-z0-9]{30,}\b"),
    ("sentry-token", r"\bsntry[us]_[A-Za-z0-9_=+/]{30,}"),
    ("posthog-key", r"\bph[cx]_[A-Za-z0-9]{30,}\b"),
    ("supabase-secret", r"\bsb_secret_[A-Za-z0-9_\-]{20,}"),
    ("supabase-access-token", r"\bsbp_[a-f0-9]{40}\b"),
    ("gitlab-token", r"\bglpat-[A-Za-z0-9_\-]{20,}"),
    ("private-key", r"-----BEGIN [A-Z ]{0,20}PRIVATE KEY-----[A-Za-z0-9+/=\\\s]{20,8000}?-----END [A-Z ]{0,20}PRIVATE KEY-----"),
]
TYPED_RE = [(k, re.compile(p, re.S)) for k, p in TYPED]
# Literal each match must contain: a cheap `in` test skips the regex on most files.
HINTS = {
    "aws-access-key-id": ("AKIA", "ASIA"), "github-token": ("ghp_", "gho_", "ghu_", "ghs_", "ghr_"),
    "github-fine-grained": ("github_pat_",), "npm-token": ("npm_",), "stripe-live-key": ("k_live_",),
    "anthropic-key": ("sk-ant-",), "openai-key": ("sk-",), "slack-token": ("xox",),
    "slack-webhook": ("hooks.slack.com",), "google-api-key": ("AIza",), "google-oauth-secret": ("GOCSPX-",),
    "huggingface-token": ("hf_",), "linear-key": ("lin_api_",), "sentry-token": ("sntryu_", "sntrys_"),
    "posthog-key": ("phc_", "phx_"), "supabase-secret": ("sb_secret_",), "supabase-access-token": ("sbp_",),
    "gitlab-token": ("glpat-",), "private-key": ("PRIVATE KEY-----",),
}


def typed_matches(text: str):
    for kind, rx in TYPED_RE:
        if any(h in text for h in HINTS[kind]):
            for m in rx.finditer(text):
                yield kind, m.group(0)
# Documentation placeholders that look like keys.
EXAMPLE_RE = re.compile(r"EXAMPLE|AKIAIOSFODNN7|ABCDEFGHIJ|123456789|XXXXXXXX|xxxxxxxx|your[_-]?(api[_-]?)?key|0000000000", re.I)

# Unlabelled pastes in prompt history: a long mixed token in a line that talks about keys.
CONTEXT_RE = re.compile(r"api[ _-]?key|secret|token|password|passwd|credential|bearer|client[ _-]?id|secrets ?manager|vault", re.I)
TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_/.\-])[A-Za-z0-9][A-Za-z0-9_\-]{19,}(?![A-Za-z0-9_/.\-])")
JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")


def is_placeholder(value: str, kind: str) -> bool:
    """Fixtures and docs: no digits, few distinct characters, or a readable word tail."""
    if kind in ("private-key", "slack-webhook"):
        return False
    body = value.split("_", 1)[-1] if "_" in value[:12] else value
    return not re.search(r"\d", body) or len(set(body)) < 10 or bool(re.search(r"[-_](secret|key|token|here|example|test|copy|placeholder)$", value, re.I))


def mask(s: str) -> str:
    return f"{s[:6]}…{s[-3:]} ({len(s)})" if len(s) > 12 else "…"


def looks_like_token(s: str) -> bool:
    if not (re.search(r"\d", s) and re.search(r"[A-Za-z]", s)):
        return False
    if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", s):  # kebab slugs, package names
        return False
    if re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", s):  # git and content hashes
        return False
    if re.fullmatch(r"[A-Za-z]+(?:_[A-Za-z]+)+\d*", s):  # SNAKE_CASE identifiers
        return False
    return len(set(s)) >= 10


def read_text(p: Path) -> str | None:
    try:
        if p.is_symlink() or not p.is_file() or p.stat().st_size > MAX_BYTES:
            return None
        b = p.read_bytes()
        if b"\x00" in b[:65536]:  # binaries (CLI executables, databases): never rewrite them
            return None
        return b.decode("utf-8", "surrogateescape")
    except OSError:
        return None


def iter_files(roots: list[Path]):
    seen = set()
    for r in roots:
        if r.is_file():
            if r not in seen:
                seen.add(r)
                yield r
            continue
        if not r.is_dir():
            continue
        for dp, dns, fns in os.walk(r):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            for f in fns:
                p = Path(dp) / f
                if p.suffix.lower() in TEXT_EXT and p not in seen:
                    seen.add(p)
                    yield p


def strings_in(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings_in(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings_in(v)


def prompt_lines(text: str):
    """Each prompt as the person typed it: JSON history lines are decoded, so escapes like \\n never stick to a value."""
    for raw in text.split("\n"):
        try:
            obj = json.loads(raw)
        except ValueError:
            yield raw
            continue
        yield from strings_in(obj)


def default_roots(extra: list[str]) -> list[Path]:
    roots = [HOME / d for d in TOOL_DIRS] + [HOME / f for f in SHELL_FILES]
    return [r for r in roots + [Path(e).expanduser() for e in extra] if r.exists()]


def scan(args) -> int:
    roots = default_roots(args.root)
    found: dict[str, dict] = {}

    def add(value, kind, where, ctx):
        e = found.setdefault(value, {"kind": kind, "files": set(), "context": ctx})
        e["files"].add(str(where))

    # 1. Prompt and shell histories: typed keys, JWTs and unlabelled pastes near key words.
    for rel in PROMPT_FILES + SHELL_FILES:
        p = HOME / rel
        t = read_text(p)
        if t is None:
            continue
        for line in prompt_lines(t):
            for kind, value in typed_matches(line):
                add(value, kind, p, "")
            if not CONTEXT_RE.search(line):
                continue
            for m in JWT_RE.finditer(line):
                add(m.group(0), "jwt-pasted", p, "")
            for m in TOKEN_RE.finditer(line):
                s = m.group(0)
                before = line[max(0, m.start() - 50):m.start()]
                if re.search(r"[?&][\w%]+=$", before):  # OAuth state, code_challenge and other URL params
                    continue
                if s not in found and looks_like_token(s):
                    add(s, "pasted-near-key-words", p, re.sub(r"\s+", " ", before)[-50:])
    # 2. Everything else: typed keys only (transcripts are too noisy for generic tokens).
    print("Scanning (a few minutes for several GB of transcripts)...", file=sys.stderr, flush=True)
    for p in iter_files(roots):
        t = read_text(p)
        if t is None:
            continue
        for kind, value in typed_matches(t):
            add(value, kind, p, "")

    items = []
    for value, e in found.items():
        if EXAMPLE_RE.search(value) or len(value) < 16 or is_placeholder(value, e["kind"]):
            continue
        items.append({"value": value, "kind": e["kind"], "files": sorted(e["files"]), "context": e["context"]})
    items.sort(key=lambda i: (i["kind"], i["value"]))
    for n, i in enumerate(items, 1):
        i["id"] = n
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(STATE, 0o700)
    fd = os.open(CANDIDATES, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"roots": [str(r) for r in roots], "items": items}, f)
    print(f"Scanned {len(roots)} locations. {len(items)} candidate secrets (values saved, 0600, to {CANDIDATES}):\n")
    for i in items:
        ctx = f'  after: "…{i["context"]}"' if i["context"] else ""
        print(f'{i["id"]:>3}  {i["kind"]:<24} {mask(i["value"]):<22} in {len(i["files"])} file(s){ctx}')
    print("\nReview the list. Drop false positives with: redact --exclude 3,7")
    return 0


def load(exclude: str | None, use_applied: bool = False):
    if not CANDIDATES.exists():
        sys.exit("No candidates saved. Run: scrub.py scan")
    data = json.loads(CANDIDATES.read_text())
    if use_applied and exclude is None and "applied" in data:
        keep = set(data["applied"])
        return [Path(r) for r in data["roots"]], [i for i in data["items"] if i["id"] in keep]
    drop = {int(x) for x in (exclude or "").split(",") if x.strip()}
    items = [i for i in data["items"] if i["id"] not in drop]
    return [Path(r) for r in data["roots"]], items


def bad_json_lines(text: str, path: Path) -> int:
    if path.suffix == ".jsonl":
        n = 0
        for ln in text.split("\n"):  # not splitlines(): U+2028 is legal inside JSON strings
            if ln.strip():
                try:
                    json.loads(ln)
                except ValueError:
                    n += 1
        return n
    if path.suffix == ".json":
        try:
            json.loads(text)
            return 0
        except ValueError:
            return 1
    return 0


def redact_text(text: str, pattern: re.Pattern, kinds: dict[str, str]) -> tuple[str, int]:
    count = 0

    def rep(m):
        nonlocal count
        count += 1
        k = m.group(0)
        # A match can start with the letter of a JSON escape (the n of \n): keep it.
        lead = k[0] if m.start() > 0 and text[m.start() - 1] == "\\" and k[0] in "ntrbfu" else ""
        return f"{lead}[REDACTED:{kinds[k]}]"

    return pattern.sub(rep, text), count


def build_pattern(items):
    kinds = {i["value"]: i["kind"] for i in items}
    alts = sorted(kinds, key=len, reverse=True)
    return re.compile("|".join(re.escape(a) for a in alts)), kinds


def redact(args) -> int:
    roots, items = load(args.exclude)
    if not items:
        print("Nothing to redact.")
        return 0
    pattern, kinds = build_pattern(items)
    total = files = 0
    skipped = []
    for p in iter_files(roots):
        t = read_text(p)
        if t is None or not pattern.search(t):
            continue
        new, n = redact_text(t, pattern, kinds)
        if bad_json_lines(new, p) > bad_json_lines(t, p):
            skipped.append(str(p))
            continue
        total += n
        files += 1
        if args.apply:
            mode = stat.S_IMODE(p.stat().st_mode)
            tmp = p.with_name(p.name + ".scrub-tmp")
            tmp.write_bytes(new.encode("utf-8", "surrogateescape"))
            os.chmod(tmp, mode)
            os.replace(tmp, p)
    if args.apply:
        data = json.loads(CANDIDATES.read_text())
        data["applied"] = [i["id"] for i in items]
        CANDIDATES.write_text(json.dumps(data))
    verb = "Redacted" if args.apply else "Dry run: would redact"
    print(f"{verb} {total} occurrence(s) of {len(items)} secret(s) in {files} file(s).")
    if skipped:
        print(f"Left {len(skipped)} file(s) unchanged because redaction would break their JSON:")
        for s in skipped[:20]:
            print("  ", s)
    if not args.apply:
        print("Run again with --apply to write the changes.")
    return 1 if skipped else 0


def verify(args) -> int:
    roots, items = load(args.exclude, use_applied=True)
    pattern, _ = build_pattern(items) if items else (None, None)
    left = {}
    if pattern:
        for p in iter_files(roots):
            t = read_text(p)
            if t is not None:
                n = len(pattern.findall(t))
                if n:
                    left[str(p)] = n
    if left:
        print(f"{sum(left.values())} occurrence(s) remain in {len(left)} file(s):")
        for f, n in list(left.items())[:20]:
            print(f"  {n:>4}  {f}")
        return 1
    print(f"Verified: none of the {len(items)} secret(s) remain. Now rotate every one at its provider, then run: scrub.py clean")
    return 0


def clean(_args) -> int:
    if CANDIDATES.exists():
        CANDIDATES.unlink()
        print(f"Deleted {CANDIDATES}")
    else:
        print("No candidate file to delete.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="scrub.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="find candidate secrets")
    s.add_argument("--root", action="append", default=[], help="extra file or folder to include (repeatable)")
    s.set_defaults(fn=scan)
    for name, fn in (("redact", redact), ("verify", verify)):
        c = sub.add_parser(name)
        c.add_argument("--exclude", help="candidate ids to leave alone, e.g. 3,7")
        if name == "redact":
            c.add_argument("--apply", action="store_true", help="write changes (default is a dry run)")
        c.set_defaults(fn=fn)
    sub.add_parser("clean", help="delete the saved candidate values").set_defaults(fn=clean)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
