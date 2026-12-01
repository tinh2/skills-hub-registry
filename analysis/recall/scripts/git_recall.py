#!/usr/bin/env python3
"""Deterministic git-history metrics for the recall skill.

Builds the commit timeline and computes the numbers recall otherwise tallies
by hand: totals, per-commit skill signature, rework percentage, first-time-
right ratio, fix-after-fix chains, reverts, time gaps, sessions, active time
and the longest rapid-fire stretch. Python stdlib only; runs read-only git
commands in the current repository, no network.

Usage:
  git_recall.py [--rev BRANCH_OR_RANGE | --all] [--since DATE] [--until DATE]
                [--fix-window-hours 48] [--session-gap-min 45] [--json] [--timeline]
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime

SEP = "\x1f"
FIX_RE = re.compile(r"^(fix|hotfix|bugfix)(\(.+?\))?!?:|\b(fix(es|ed)?|bug|broken|regression|oops|typo|hotfix)\b", re.I)
REVERT_RE = re.compile(r"^revert\b|this reverts commit", re.I)
SIGNATURES = [
    ("/iterate --fast", r"initial implementation|\bharden|final cleanup"),
    ("/iterate", r"\biteration \d+"),
    ("/iterate-review", r"review (finding|fix)|address(ed)? review"),
    ("/analyze", r"domain analysis|consistency|self-healing"),
    ("/arch-review", r"design review|implementation review|arch(itecture)? review"),
    ("/qa", r"\bqa\b|endpoint fixes|screen fixes"),
    ("/ux", r"\bux\b|accessibility|\ba11y\b|design system"),
    ("/story-implementer", r"\b(STORY|DEV)-\d+"),
    ("/spec", r"\bspec\b|stor(y|ies) backlog|\bstories\b"),
    ("/mvp", r"\bmvp\b|analysis doc"),
    ("/build", r"\bphase \d|scaffold"),
]
SIGNATURES = [(n, re.compile(p, re.I)) for n, p in SIGNATURES]


def git(args):
    return subprocess.run(["git"] + args, capture_output=True, text=True, check=True).stdout


def load(args):
    cmd = ["log", "--reverse", "--numstat", f"--format=format:@@{SEP}%H{SEP}%aI{SEP}%an{SEP}%s{SEP}%D"]
    if args.all:
        cmd.append("--all")
    if args.since:
        cmd.append(f"--since={args.since}")
    if args.until:
        cmd.append(f"--until={args.until}")
    if args.rev:
        cmd.append(args.rev)
    commits = []
    for block in git(cmd).split("@@" + SEP)[1:]:
        head, *rest = block.split("\n")
        sha, date, author, subject, refs = (head.split(SEP) + [""] * 5)[:5]
        files, add, rem = [], 0, 0
        for line in rest:
            parts = line.split("\t")
            if len(parts) == 3:
                a, r, f = parts
                add += int(a) if a.isdigit() else 0
                rem += int(r) if r.isdigit() else 0
                files.append(f)
        commits.append({"sha": sha[:10], "date": date, "ts": datetime.fromisoformat(date), "author": author,
                        "subject": subject, "refs": refs, "files": files, "added": add, "removed": rem})
    return commits


def classify(subject):
    for name, rx in SIGNATURES:
        if rx.search(subject):
            return name
    return "manual"


def fmt_minutes(m):
    return f"{m / 60:.1f}h" if m >= 90 else f"{m:.0f}m"


def analyze(commits, fix_window_h, session_gap_min):
    n = len(commits)
    for c in commits:
        c["is_fix"] = bool(FIX_RE.search(c["subject"]))
        c["is_revert"] = bool(REVERT_RE.search(c["subject"]))
        c["skill"] = classify(c["subject"])

    # first-time-right: a non-fix commit "stuck" if no later fix touched any of its files within the window
    stuck = followed = 0
    for i, c in enumerate(commits):
        if c["is_fix"] or not c["files"]:
            continue
        fs = set(c["files"])
        hit = any(d["is_fix"] and fs & set(d["files"]) and (d["ts"] - c["ts"]).total_seconds() <= fix_window_h * 3600
                  for d in commits[i + 1:])
        followed += hit
        stuck += not hit
        c["followed_by_fix"] = hit

    # fix-after-fix chains: consecutive fix commits sharing at least one file
    chains, cur = [], []
    for c in commits:
        if c["is_fix"] and cur and set(c["files"]) & set().union(*(set(x["files"]) for x in cur)):
            cur.append(c)
        else:
            if len(cur) >= 2:
                chains.append(cur)
            cur = [c] if c["is_fix"] else []
    if len(cur) >= 2:
        chains.append(cur)

    hot = Counter(f for c in commits if c["is_fix"] for f in c["files"])

    gaps = [(commits[i]["ts"] - commits[i - 1]["ts"]).total_seconds() / 60 for i in range(1, n)]
    sessions, start = [], 0
    for i, g in enumerate(gaps, 1):
        if g > session_gap_min:
            sessions.append((start, i - 1))
            start = i
    if n:
        sessions.append((start, n - 1))
    active = sum((commits[b]["ts"] - commits[a]["ts"]).total_seconds() / 60 for a, b in sessions)
    wall = (commits[-1]["ts"] - commits[0]["ts"]).total_seconds() / 60 if n > 1 else 0

    best, run_start = (0, 0, 0), 0
    for i in range(1, n + 1):
        if i == n or gaps[i - 1] > 5:
            if i - run_start > best[0]:
                best = (i - run_start, run_start, i - 1)
            run_start = i

    fixes = sum(c["is_fix"] for c in commits)
    return {
        "commits": n,
        "authors": dict(Counter(c["author"] for c in commits).most_common()),
        "first_commit": commits[0]["date"] if n else None, "last_commit": commits[-1]["date"] if n else None,
        "files_changed": len({f for c in commits for f in c["files"]}),
        "lines_added": sum(c["added"] for c in commits), "lines_removed": sum(c["removed"] for c in commits),
        "fix_commits": fixes, "revert_commits": sum(c["is_revert"] for c in commits),
        "rework_pct": round(100 * fixes / n, 1) if n else 0,
        "first_time_right_ratio": round(stuck / (stuck + followed), 2) if stuck + followed else None,
        "first_time_right_counts": {"stuck": stuck, "followed_by_fix": followed},
        "skills": dict(Counter(c["skill"] for c in commits).most_common()),
        "skill_sequence": [s for i, s in enumerate(c["skill"] for c in commits) if s != "manual" and (i == 0 or s != commits[i - 1]["skill"])],
        "fix_chains": [{"length": len(ch), "commits": [f"{x['sha']} {x['subject']}" for x in ch]} for ch in chains],
        "rework_hotspots": [{"file": f, "fix_commits": k} for f, k in hot.most_common(10) if k >= 2],
        "gaps": {
            "rapid_fire_lt_5m": sum(g < 5 for g in gaps), "pauses_gt_2h": sum(g > 120 for g in gaps),
            "median_min": round(sorted(gaps)[len(gaps) // 2], 1) if gaps else None,
            "longest": fmt_minutes(max(gaps)) if gaps else None,
        },
        "sessions": len(sessions), "active_time": fmt_minutes(active), "wall_clock": fmt_minutes(wall),
        "longest_rapid_fire": {"commits": best[0], "from": commits[best[1]]["sha"] if n else None,
                                "to": commits[best[2]]["sha"] if n else None},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rev", help="branch, tag or range (e.g. main..feature)")
    ap.add_argument("--all", action="store_true", help="all refs")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--fix-window-hours", type=float, default=48)
    ap.add_argument("--session-gap-min", type=float, default=45)
    ap.add_argument("--timeline", action="store_true", help="print the chronological event table")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        commits = load(args)
    except subprocess.CalledProcessError as exc:
        sys.exit(f"git failed: {exc.stderr.strip()}")
    if not commits:
        sys.exit("No commits in scope.")
    rep = analyze(commits, args.fix_window_hours, args.session_gap_min)
    if args.json:
        rep["timeline"] = [{k: c[k] for k in ("sha", "date", "author", "subject", "refs", "added", "removed", "skill", "is_fix")} | {"files": len(c["files"])} for c in commits]
        json.dump(rep, sys.stdout, indent=2)
        print()
        return
    if args.timeline:
        print("| # | Timestamp | Author | Commit Message | Files Changed | Branch | Skill |")
        print("|---|---|---|---|---|---|---|")
        for i, c in enumerate(commits, 1):
            print(f"| {i} | {c['date'][:16].replace('T', ' ')} | {c['author']} | {c['subject'].replace('|', '/')} | {len(c['files'])} | {c['refs']} | {c['skill']} |")
        print()
    r = rep
    print(f"Commits: {r['commits']} by {len(r['authors'])} author(s), {r['first_commit'][:10]} .. {r['last_commit'][:10]}")
    print(f"Scope: {r['files_changed']} files, +{r['lines_added']} / -{r['lines_removed']} lines")
    print(f"Fix commits: {r['fix_commits']} | reverts: {r['revert_commits']} | rework: {r['rework_pct']}%")
    ftr = r["first_time_right_counts"]
    print(f"First-time-right: {r['first_time_right_ratio']} ({ftr['stuck']} stuck, {ftr['followed_by_fix']} followed by a fix within {args.fix_window_hours:g}h)")
    print("Skill signatures: " + ", ".join(f"{k} {v}" for k, v in r["skills"].items()))
    print("Skill sequence: " + (" -> ".join(r["skill_sequence"]) or "none detected"))
    g = r["gaps"]
    print(f"Gaps: {g['rapid_fire_lt_5m']} under 5m, {g['pauses_gt_2h']} over 2h, median {g['median_min']}m, longest {g['longest']}")
    print(f"Sessions: {r['sessions']} | active {r['active_time']} of {r['wall_clock']} wall clock")
    lr = r["longest_rapid_fire"]
    print(f"Longest rapid-fire stretch: {lr['commits']} commits ({lr['from']}..{lr['to']})")
    if r["fix_chains"]:
        print("\nFix-after-fix chains:")
        for ch in r["fix_chains"]:
            print(f"  {ch['length']} fixes: " + " | ".join(ch["commits"]))
    if r["rework_hotspots"]:
        print("\nRework hotspots (files touched by fix commits):")
        for h in r["rework_hotspots"]:
            print(f"  {h['fix_commits']:3d}  {h['file']}")


if __name__ == "__main__":
    main()
