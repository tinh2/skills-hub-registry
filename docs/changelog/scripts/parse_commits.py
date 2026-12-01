#!/usr/bin/env python3
"""Commit parser for the changelog skill.

Reads git history (read-only `git tag` / `git log` with fixed arguments, no
shell), splits commits at version tags, classifies each commit into a
keep-a-changelog section (conventional prefixes, `!` and BREAKING CHANGE,
keyword fallback for non-conventional messages), extracts scope, PR and
issue numbers, drops merges and version bumps, and prints a draft changelog
in Markdown plus per-version counts. Python stdlib only.

Usage:
  parse_commits.py [REPO] [--since TAG] [--unreleased] [--json]
"""
import argparse
import json
import re
import subprocess
import sys

CONV = re.compile(r"^(\w+)(?:\(([^)]*)\))?(!)?:\s*(.+)$")
SECTION = {"feat": "Added", "fix": "Fixed", "perf": "Changed", "refactor": "Changed",
           "revert": "Removed", "docs": "Documentation", "test": "Tests", "chore": "Chores",
           "ci": "CI/CD", "style": "Style", "build": "Build"}
ORDER = ["Breaking Changes", "Added", "Fixed", "Changed", "Deprecated", "Removed", "Security",
         "Documentation", "Other Changes", "Tests", "Chores", "CI/CD", "Style", "Build"]
LOW_VALUE = {"Chores", "CI/CD", "Style", "Build", "Tests"}
PR = re.compile(r"\(#(\d+)\)|Merge pull request #(\d+)")
ISSUE = re.compile(r"\b(?:fix(?:es|ed)?|close[sd]?|resolve[sd]?)\s+#(\d+)", re.I)
BUMP = re.compile(r"^(chore(\(release\))?:\s*)?(release|bump version|v?\d+\.\d+\.\d+$)", re.I)
SEC = re.compile(r"\b(security|vulnerab|cve-|xss|csrf|injection)", re.I)
DEPR = re.compile(r"\bdeprecat", re.I)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def classify(subject, body):
    m = CONV.match(subject)
    if m:
        typ, scope, bang, desc = m.groups()
        typ = typ.lower()
        if bang or "BREAKING CHANGE" in body:
            sec = "Breaking Changes"
        elif typ == "fix" and SEC.search(subject):
            sec = "Security"
        elif DEPR.search(subject):
            sec = "Deprecated"
        else:
            sec = SECTION.get(typ, "Other Changes")
        return sec, scope, desc
    s = subject.lower()
    if "BREAKING CHANGE" in body:
        sec = "Breaking Changes"
    elif re.search(r"\b(fix|bug|patch|resolve)", s):
        sec = "Security" if SEC.search(s) else "Fixed"
    elif re.search(r"\b(add|new|feature|implement)", s):
        sec = "Added"
    elif re.search(r"\b(update|upgrade|bump)", s):
        sec = "Chores"
    elif re.search(r"\b(remove|delete|deprecate)", s):
        sec = "Deprecated" if "deprecat" in s else "Removed"
    else:
        sec = "Other Changes"
    return sec, None, subject


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--since", help="only commits after this tag")
    ap.add_argument("--unreleased", action="store_true", help="only commits after the latest tag")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    tags = [t for t in git(a.repo, "tag", "--sort=-version:refname").split() if t]
    tag_at = {}
    for t in tags:
        h = git(a.repo, "rev-list", "-n1", t).strip()
        d = git(a.repo, "log", "-1", "--format=%as", t).strip()
        tag_at.setdefault(h, (t, d))
    since = a.since or (tags[0] if a.unreleased and tags else None)
    rng = [f"{since}..HEAD"] if since else []
    raw = git(a.repo, "log", "--format=%H%x1f%as%x1f%an%x1f%s%x1f%b%x1e", *rng)
    versions, cur = [], {"version": "Unreleased", "date": None, "entries": []}
    versions.append(cur)
    parsed = skipped = 0
    for rec in raw.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        h, date, author, subject, body = (rec.split("\x1f") + [""] * 5)[:5]
        if h in tag_at:
            cur = {"version": tag_at[h][0], "date": tag_at[h][1], "entries": []}
            versions.append(cur)
        parsed += 1
        if subject.startswith("Merge ") and not PR.search(subject) or BUMP.match(subject):
            skipped += 1
            continue
        sec, scope, desc = classify(subject, body)
        pr = next((g for m in PR.finditer(subject + " " + body) for g in m.groups() if g), None)
        issues = sorted(set(ISSUE.findall(subject + " " + body)))
        cur["entries"].append({"section": sec, "scope": scope, "text": PR.sub("", desc).strip(),
                               "pr": pr, "issues": issues, "author": author, "date": date})
    versions = [v for v in versions if v["entries"] or v["version"] != "Unreleased"]
    for v in versions:  # collapse exact duplicate texts
        seen, keep = set(), []
        for e in v["entries"]:
            k = (e["section"], e["text"].lower())
            if k not in seen:
                seen.add(k)
                keep.append(e)
        v["entries"] = keep
        v["counts"] = {s: sum(e["section"] == s for e in keep) for s in ORDER if any(e["section"] == s for e in keep)}
    remote = ""
    try:
        remote = git(a.repo, "remote", "get-url", "origin").strip()
    except subprocess.CalledProcessError:
        pass
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", remote)
    base = f"https://github.com/{m.group(1)}" if m else None
    out = {"commits_parsed": parsed, "commits_skipped": skipped, "remote": base, "versions": versions}
    if a.json:
        print(json.dumps(out, indent=2))
        return
    print(f"<!-- parsed {parsed} commits, skipped {skipped} (merges, version bumps) -->")
    for v in versions:
        print(f"\n## [{v['version']}]" + (f" - {v['date']}" if v["date"] else ""))
        user_facing = [s for s in v["counts"] if s not in LOW_VALUE]
        for s in ORDER:
            es = [e for e in v["entries"] if e["section"] == s]
            if not es or (s in LOW_VALUE and user_facing):
                continue
            print(f"\n### {s}")
            for e in es:
                ref = f" ([#{e['pr']}]({base}/pull/{e['pr']}))" if e["pr"] and base else (f" (#{e['pr']})" if e["pr"] else "")
                sc = f"**{e['scope']}:** " if e["scope"] else ""
                print(f"- {sc}{e['text'][:1].upper() + e['text'][1:]}{ref}")
    if base:
        print()
        names = [v["version"] for v in versions]
        for i, n in enumerate(names):
            if i + 1 < len(names):
                to = "HEAD" if n == "Unreleased" else n
                print(f"[{n}]: {base}/compare/{names[i + 1]}...{to}")
            elif n != "Unreleased":
                print(f"[{n}]: {base}/releases/tag/{n}")
    print("\n| Version | Date | " + " | ".join(ORDER[:4]) + " |")
    print("|---|---|" + "---|" * 4)
    for v in versions:
        print(f"| {v['version']} | {v['date'] or '--'} | " + " | ".join(str(v["counts"].get(s, 0)) for s in ORDER[:4]) + " |")


if __name__ == "__main__":
    sys.exit(main())
