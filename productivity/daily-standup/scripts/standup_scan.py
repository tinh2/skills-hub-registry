#!/usr/bin/env python3
"""Local git data gatherer for the daily-standup skill.

Phases 1 and 2 without the busywork: finds repos (given paths, or every
directory one level under a parent that has .git, plus the parent itself),
then per repo reports commits since the window grouped by author with
branch names, stale local branches (no commit in --stale-days, long-lived
main/master/develop/release/* excluded), and uncommitted work split into
staged / unstaged / untracked with the current branch.

PR and CI data stay with the gh CLI. Save its JSON and pass it in to have it
classified here instead of by hand:
  gh pr list --repo O/R --state open --json number,title,author,headRefName,statusCheckRollup,createdAt,updatedAt,reviewDecision > prs.json
  gh run list --repo O/R --limit 10 --json databaseId,name,status,conclusion,headBranch,createdAt > runs.json
  standup_scan.py path/to/repo --prs prs.json --runs runs.json
(--prs/--runs apply to the single repo given; repeat the run per repo.)

Runs git read-only with fixed arguments, never the network. Stdlib only.

Usage:
  standup_scan.py [REPO_OR_PARENT ...] [--since "24 hours ago"] [--stale-days 7]
                  [--prs FILE] [--runs FILE] [--json]
"""
import argparse
import collections
import datetime as dt
import json
import os
import re
import subprocess
import sys

LONG_LIVED = re.compile(r"^(main|master|develop|development|trunk|release/.*)$")


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=60)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or f"git {args[0]} failed")
    return p.stdout


def normalize_since(s):
    m = re.fullmatch(r"(\d+)\s*([hdw])", s.strip())
    if m:
        return f"{m.group(1)} {dict(h='hours', d='days', w='weeks')[m.group(2)]} ago"
    return s


def discover(targets):
    repos = []
    for t in targets or ["."]:
        t = os.path.abspath(os.path.expanduser(t))
        if os.path.exists(os.path.join(t, ".git")):
            repos.append(t)
        if os.path.isdir(t):
            for d in sorted(os.listdir(t)):
                p = os.path.join(t, d)
                if os.path.isdir(p) and os.path.exists(os.path.join(p, ".git")) and p not in repos:
                    repos.append(p)
    return repos


def scan_repo(repo, since, stale_days):
    r = {"repo": os.path.basename(repo), "path": repo, "errors": []}
    try:
        r["branch"] = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    except RuntimeError as e:
        r["errors"].append(str(e))
        return r
    try:
        out = git(repo, "log", f"--since={since}", "--all", "--no-merges", "--format=%h%x1f%an%x1f%s%x1f%D%x1f%cI")
        by = collections.defaultdict(list)
        for line in out.splitlines():
            h, an, subj, refs, when = line.split("\x1f")
            by[an].append({"sha": h, "subject": subj, "refs": refs, "date": when})
        r["commits_total"] = sum(len(v) for v in by.values())
        r["commits_by_author"] = dict(by)
        r["notable"] = [c["subject"] for v in by.values() for c in v
                        if re.search(r"\b(deploy|release|v\d+\.\d+|hotfix)\b", c["subject"], re.I)]
        br = git(repo, "branch", "--all", "--contains", "HEAD", "--format=%(refname:short)") if by else ""
        r["branches_touched"] = sorted({b for v in by.values() for c in v for b in
                                        (x.strip().replace("HEAD -> ", "") for x in c["refs"].split(",")) if b and "tag:" not in b}
                                       or set(br.split()))
    except RuntimeError as e:
        r["errors"].append(str(e))
    try:
        now = dt.datetime.now(dt.timezone.utc)
        stale = []
        for line in git(repo, "for-each-ref", "--sort=-committerdate",
                        "--format=%(refname:short)%09%(committerdate:iso-strict)", "refs/heads/").splitlines():
            name, when = line.split("\t")
            age = (now - dt.datetime.fromisoformat(when)).days
            if age >= stale_days and not LONG_LIVED.match(name):
                stale.append({"branch": name, "age_days": age})
        r["stale_branches"] = stale
    except (RuntimeError, ValueError) as e:
        r["errors"].append(str(e))
    try:
        staged, unstaged, untracked = [], [], []
        for line in git(repo, "status", "--porcelain").splitlines():
            x, y, path = line[0], line[1], line[3:]
            if line.startswith("??"):
                untracked.append(path)
                continue
            if x != " ":
                staged.append(path)
            if y != " ":
                unstaged.append(path)
        r["uncommitted"] = {"staged": staged, "unstaged": unstaged, "untracked": len(untracked),
                            "untracked_sample": untracked[:10]}
    except RuntimeError as e:
        r["errors"].append(str(e))
    return r


def classify_prs(prs, stale_days):
    now = dt.datetime.now(dt.timezone.utc)
    out = []
    for p in prs:
        checks = p.get("statusCheckRollup") or []
        states = [(c.get("conclusion") or c.get("state") or c.get("status") or "").upper() for c in checks]
        if any(s in ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED") for s in states):
            ci = "Failing"
        elif any(s in ("PENDING", "IN_PROGRESS", "QUEUED", "EXPECTED", "") for s in states):
            ci = "Pending"
        else:
            ci = "Passing" if checks else "No checks"
        review = {"APPROVED": "Approved", "CHANGES_REQUESTED": "Changes requested"}.get(p.get("reviewDecision") or "", "Needs review")
        created = dt.datetime.fromisoformat(p["createdAt"].replace("Z", "+00:00"))
        updated = dt.datetime.fromisoformat((p.get("updatedAt") or p["createdAt"]).replace("Z", "+00:00"))
        out.append({"number": p.get("number"), "title": p.get("title"), "author": (p.get("author") or {}).get("login"),
                    "branch": p.get("headRefName"), "ci": ci, "review": review,
                    "age_days": (now - created).days, "idle_days": (now - updated).days,
                    "stale": (now - created).days > stale_days and (now - updated).days > stale_days})
    return out


def classify_runs(runs):
    return [{"workflow": r.get("name"), "branch": r.get("headBranch"), "id": r.get("databaseId"),
             "state": "failed" if r.get("conclusion") == "failure" else "running"}
            for r in runs if r.get("conclusion") == "failure" or r.get("status") == "in_progress"]


def priorities(repos):
    pri = []
    for r in repos:
        for run in r.get("failing_runs", []):
            if run["state"] == "failed":
                pri.append((1, f"[{r['repo']}] fix failing CI: {run['workflow']} on {run['branch']}"))
        for p in r.get("prs", []):
            if p["ci"] == "Failing":
                pri.append((1, f"[{r['repo']}] PR #{p['number']} has failing checks"))
            if p["review"] == "Changes requested":
                pri.append((2, f"[{r['repo']}] address review on PR #{p['number']} {p['title']}"))
            if p["review"] == "Approved" and p["ci"] == "Passing":
                pri.append((3, f"[{r['repo']}] merge approved PR #{p['number']}"))
        if r.get("stale_branches"):
            pri.append((4, f"[{r['repo']}] clean up {len(r['stale_branches'])} stale branch(es)"))
        u = r.get("uncommitted") or {}
        if u.get("staged") or u.get("unstaged"):
            pri.append((5, f"[{r['repo']}] commit or stash work on {r.get('branch')}"))
    return [t for _, t in sorted(pri)][:5]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("targets", nargs="*")
    ap.add_argument("--since", default="24 hours ago")
    ap.add_argument("--stale-days", type=int, default=7)
    ap.add_argument("--prs", help="file with `gh pr list --json ...` output (single repo)")
    ap.add_argument("--runs", help="file with `gh run list --json ...` output (single repo)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repos = discover(a.targets)
    if not repos:
        sys.exit("no git repositories found")
    since = normalize_since(a.since)
    data = [scan_repo(p, since, a.stale_days) for p in repos]
    if (a.prs or a.runs) and len(data) != 1:
        sys.exit("--prs/--runs need exactly one repo")
    if a.prs:
        with open(a.prs, encoding="utf-8") as f:
            data[0]["prs"] = classify_prs(json.load(f), a.stale_days)
    if a.runs:
        with open(a.runs, encoding="utf-8") as f:
            data[0]["failing_runs"] = classify_runs(json.load(f))
    result = {"since": since, "repos": data, "total_commits": sum(r.get("commits_total", 0) for r in data),
              "priorities": priorities(data)}
    if a.json:
        print(json.dumps(result, indent=2))
        return
    print(f"Window: since {since}   repos: {len(data)}   commits: {result['total_commits']}")
    for r in data:
        print(f"\n## {r['repo']}  ({r.get('branch', '?')})  {r['path']}")
        for e in r["errors"]:
            print(f"  ! {e}")
        for au, cs in (r.get("commits_by_author") or {}).items():
            print(f"  {au}: {len(cs)} commit(s)")
            for c in cs[:8]:
                print(f"    {c['sha']} {c['subject']}")
        if r.get("notable"):
            print("  notable: " + "; ".join(r["notable"]))
        for p in r.get("prs", []):
            print(f"  PR #{p['number']} {p['title']} [{p['ci']}, {p['review']}, {p['age_days']}d old{', STALE' if p['stale'] else ''}]")
        for run in r.get("failing_runs", []):
            print(f"  CI {run['state']}: {run['workflow']} on {run['branch']} (run {run['id']})")
        if r.get("stale_branches"):
            print("  stale branches: " + ", ".join(f"{b['branch']} ({b['age_days']}d)" for b in r["stale_branches"]))
        u = r.get("uncommitted")
        if u and (u["staged"] or u["unstaged"] or u["untracked"]):
            print(f"  uncommitted: {len(u['staged'])} staged, {len(u['unstaged'])} unstaged, {u['untracked']} untracked")
    if result["priorities"]:
        print("\nSuggested priorities:")
        for i, t in enumerate(result["priorities"], 1):
            print(f"  {i}. {t}")


if __name__ == "__main__":
    main()
