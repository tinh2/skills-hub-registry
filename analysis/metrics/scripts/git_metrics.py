#!/usr/bin/env python3
"""Compute the metrics skill's M1-M8, D1-D4 and C1-C3 from a git repository.

Runs read-only git commands (log, tag, rev-list, ls-files) with argument
lists, never through a shell, and computes: commit prefix distribution
(conventional prefixes plus custom prefixes seen 3+ times in the first 100
commits), skill signatures, fix:feat ratio, QA pass clusters, top-5 rework
hotspot score, iteration convergence, first-time-right ratio, scale/a11y
retrofit counts, test coverage ratio, deployment frequency, lead time,
MTTR approximation, change failure rate, churn rate, net growth and refactor
ratio, each with target and PASS/WARN/FAIL status. With --baseline FILE (JSON
written earlier by --json) it adds deltas. No network. Python stdlib only.

Usage:
  git_metrics.py [REPO] [--json] [--baseline prev.json]
"""
import argparse, json, os, re, subprocess, sys
from collections import Counter
from datetime import datetime

STD = ["feat", "fix", "test", "refactor", "docs", "chore", "perf", "ci", "build", "style"]
PREFIX = re.compile(r"^(\w+)(\([^)]*\))?!?:")
SIGS = {"/iterate": r"iteration \d+", "/iterate-review": r"review iteration|iterate-review",
        "/qa": r"\(qa\)|qa fixes|qa audit", "/ux": r"\(ux\)|\(a11y\)|accessibility", "/scale-audit": r"\(scale\)|scalability",
        "/arch-review": r"arch-review|design review", "/analyze": r"domain analysis|domain consistency"}
# name: (lower_is_better, target, warn_band) ; status PASS if meets target, WARN within band, else FAIL
TARGETS = {"M1": (True, 1.0, 1.5), "M2": (True, 2, 4), "M3": (True, 50, 100), "M4": (True, 3, 5), "M5": (False, 0.5, 0.35),
           "M6": (True, 0, 2), "M7": (True, 0, 2), "M8": (False, 0.3, 0.15), "D1": (False, 1.0, 0.25),
           "D2": (True, 7, 14), "D3": (True, 24, 72), "D4": (True, 0.15, 0.25), "C3": (False, 0.2, 0.1)}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def ts(s):
    return datetime.strptime(s.strip()[:19], "%Y-%m-%d %H:%M:%S")


def status(k, v):
    if v is None or k not in TARGETS:
        return "N/A"
    low, tgt, band = TARGETS[k]
    if low:
        return "PASS" if v <= tgt else "WARN" if v <= band else "FAIL"
    return "PASS" if v >= tgt else "WARN" if v >= band else "FAIL"


def compute(repo):
    raw = git(repo, "log", "--reverse", "--format=%H|%ai|%s")
    commits = [l.split("|", 2) for l in raw.splitlines() if l.count("|") >= 2]
    if not commits:
        sys.exit("no commits")
    custom = Counter(m.group(1).lower() for _, _, s in commits[:100] if (m := PREFIX.match(s)) and m.group(1).lower() not in STD)
    custom = [p for p, c in custom.items() if c >= 3]
    kinds, types = Counter(), []
    for h, d, s in commits:
        m = PREFIX.match(s)
        k = m.group(1).lower() if m and (m.group(1).lower() in STD or m.group(1).lower() in custom) else "uncategorized"
        kinds[k] += 1
        types.append(k)
    sig = {n: [i for i, (_, _, s) in enumerate(commits) if re.search(rx, s, re.I)] for n, rx in SIGS.items()}
    feat, fix, test = kinds["feat"], kinds["fix"], kinds["test"]
    dates = [ts(d) for _, d, _ in commits]
    days = max((dates[-1] - dates[0]).days, 1)

    def clusters(idx):
        n, prev = 0, None
        for i in idx:
            if prev is None or i - prev > 1:
                n += 1
            prev = i
        return n
    # iteration convergence: sessions start when the iteration number does not increase
    sessions, iters, last = 0, 0, None
    for _, _, s in commits:
        m = re.search(r"iteration (\d+)", s, re.I)
        if m:
            n = int(m.group(1)); iters += 1
            if last is None or n <= last:
                sessions += 1
            last = n
    files = Counter(l for l in git(repo, "log", "--name-only", "--format=").splitlines() if l.strip())
    hot = files.most_common(5)
    # tags and lead time
    tags = []
    for l in git(repo, "tag", "--sort=creatordate", "--format=%(refname:short)|%(creatordate:iso)").splitlines():
        if "|" in l and l.split("|")[1].strip():
            tags.append((l.split("|")[0], ts(l.split("|")[1])))
    first_tag = {}
    for name, when in tags:
        for h in git(repo, "rev-list", name).split():
            first_tag.setdefault(h, when)
    leads = [(first_tag[h] - ts(d)).total_seconds() / 86400 for (h, d, _), t in zip(commits, types)
             if t == "feat" and h in first_tag]
    # MTTR approximation: mean gap (hours) between consecutive fix commits in a cluster
    gaps = [(dates[i] - dates[i - 1]).total_seconds() / 3600 for i in range(1, len(types))
            if types[i] == "fix" and types[i - 1] == "fix"]
    substantive = sum(c for k, c in kinds.items() if k not in ("docs", "chore", "style", "ci"))
    # churn
    add = rem = refac = 0
    cur_a = cur_r = None
    for l in git(repo, "log", "--numstat", "--format=@@%H").splitlines():
        if l.startswith("@@"):
            if cur_a is not None and cur_r > cur_a:
                refac += 1
            cur_a = cur_r = 0
            continue
        p = l.split("\t")
        if len(p) == 3 and p[0].isdigit() and p[1].isdigit():
            a, r = int(p[0]), int(p[1]); add += a; rem += r; cur_a += a; cur_r += r
    if cur_a is not None and cur_r > cur_a:
        refac += 1
    total_lines = 0
    for f in git(repo, "ls-files").splitlines():
        try:
            with open(os.path.join(repo, f), "rb") as fh:
                b = fh.read(2_000_000)
            if b"\0" not in b[:4096]:
                total_lines += b.count(b"\n")
        except OSError:
            pass
    weeks = max(days / 7, 1)
    m = {
        "M1": round(fix / feat, 2) if feat else None, "M2": clusters(sig["/qa"]), "M3": sum(c for _, c in hot),
        "M4": round(iters / sessions, 2) if sessions else None, "M5": round(feat / (feat + fix), 2) if feat + fix else None,
        "M6": sum(1 for _, _, s in commits if re.match(r"fix\(scale", s, re.I)),
        "M7": sum(1 for _, _, s in commits if re.match(r"fix\(a11y", s, re.I)),
        "M8": round(test / feat, 2) if feat else None,
        "D1": round(len(tags) / weeks, 2) if tags else None,
        "D2": round(sum(leads) / len(leads), 1) if leads else None,
        "D3": round(sum(gaps) / len(gaps), 1) if gaps else None,
        "D4": round(fix / substantive, 3) if substantive else None,
        "C1": round((add + rem) / total_lines, 2) if total_lines else None,
        "C2": round((add - rem) / len(commits), 1), "C3": round(refac / len(commits), 2),
    }
    return {"repo": os.path.abspath(repo), "first_commit": str(dates[0].date()), "last_commit": str(dates[-1].date()),
            "commits": len(commits), "days": days, "active_days": len({d.date() for d in dates}),
            "custom_prefixes": custom, "prefixes": dict(kinds.most_common()),
            "skill_signatures": {k: len(v) for k, v in sig.items() if v}, "hotspots": hot, "tags": len(tags),
            "lines_added": add, "lines_removed": rem, "repo_lines": total_lines,
            "metrics": {k: {"value": v, "status": status(k, v)} for k, v in m.items()}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--baseline")
    a = ap.parse_args()
    r = compute(a.repo)
    if a.baseline:
        b = json.load(open(a.baseline))["metrics"]
        for k, v in r["metrics"].items():
            old = b.get(k, {}).get("value")
            if v["value"] is not None and old is not None:
                v["baseline"] = old
                v["delta"] = round(v["value"] - old, 3)
                same = abs(v["delta"]) <= 0.05 * abs(old) if old else v["delta"] == 0
                low = TARGETS.get(k, (True,))[0]
                v["trend"] = "Unchanged" if same else "Improved" if (v["delta"] < 0) == low else "Regressed"
    if a.json:
        print(json.dumps(r, indent=2)); return 0
    print(f"{r['repo']}: {r['first_commit']} -> {r['last_commit']} ({r['commits']} commits over {r['days']} days, {r['active_days']} active)")
    print("Custom prefixes: " + (", ".join(r["custom_prefixes"]) or "none"))
    tot = r["commits"]
    print("Prefixes: " + ", ".join(f"{k} {c} ({100*c/tot:.0f}%)" for k, c in r["prefixes"].items()))
    print("Skill signatures: " + (", ".join(f"{k} {c}" for k, c in r["skill_signatures"].items()) or "none"))
    for k, v in r["metrics"].items():
        extra = f"  baseline {v['baseline']} delta {v['delta']:+} {v['trend']}" if "delta" in v else ""
        val = "n/a (no tags: tag releases to enable)" if v["value"] is None and k in ("D1", "D2") and not r["tags"] else v["value"]
        print(f"  {k:<3} {str(val):<12} {v['status']}{extra}")
    print("Top 5 hotspots: " + ", ".join(f"{f} ({c})" for f, c in r["hotspots"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
