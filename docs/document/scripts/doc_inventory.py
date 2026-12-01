#!/usr/bin/env python3
"""Documentation inventory and coverage scorer for the document skill.

Detects the stack from config files, counts commits and checks for tests, CI
and deployment/monitoring config to pick a maturity tier (Greenfield, Active
Development, Mature, Production), then finds each documentation type from the
skill's checklist (README, changelog, contributing, license, code of conduct,
API docs, ADRs, runbook, onboarding, diagrams). Each found doc gets its last
change date (git log, falling back to file mtime) and a status: PASS (changed
within 90 days), STALE (90+ days), MISSING (required/recommended for the tier
but absent), OPTIONAL-MISSING or N/A. License and code of conduct never go stale. Prints the coverage score
(PASS / Required+Recommended * 100) and the sub-skill to run for each gap.
Runs git read-only with fixed arguments; no network. Python stdlib only.

Usage:
  doc_inventory.py [REPO_DIR] [--tier TIER] [--json]
"""
import argparse
import fnmatch
import json
import os
import subprocess
import sys
import time

SKIP = {".git", "node_modules", "dist", "build", ".next", "vendor", ".venv", "venv", "__pycache__",
        "target", ".dart_tool", "Pods", "coverage", ".cache"}
STACK = {"package.json": "Node.js", "tsconfig.json": "TypeScript", "pubspec.yaml": "Flutter/Dart",
         "Cargo.toml": "Rust", "go.mod": "Go", "pyproject.toml": "Python", "requirements.txt": "Python",
         "setup.py": "Python", "Gemfile": "Ruby", "pom.xml": "Java", "build.gradle": "Java/Kotlin",
         "build.gradle.kts": "Kotlin", "Dockerfile": "Docker", "docker-compose.yml": "Docker Compose"}
TIERS = ["Greenfield", "Active Development", "Mature", "Production"]
# doc type: (patterns, [greenfield, active, mature, production], sub-skill)
DOCS = {
    "README": (["README.md", "README", "readme.md", "README.rst"], "RRRR", "/readme"),
    "Changelog": (["CHANGELOG.md", "CHANGES.md", "HISTORY.md"], "OXRR", "/changelog"),
    "Contributing": (["CONTRIBUTING.md", "docs/contributing.md"], "OOXX", "/onboarding"),
    "License": (["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"], "RRRR", None),
    "Code of Conduct": (["CODE_OF_CONDUCT.md"], "OOOO", None),
    "API Docs": (["openapi.yaml", "openapi.json", "swagger.yaml", "swagger.json", "docs/api/*", "api-docs/*",
                  "*.graphql", "*.graphqls", "*.postman_collection.json"], "OXRR", "/api-docs"),
    "ADRs": (["docs/adr/*", "adr/*", "decisions/*", "docs/decisions/*"], "OOXR", "/adr"),
    "Runbook": (["docs/runbook*", "runbook/*", "playbooks/*", "RUNBOOK.md", "docs/incidents/*", "INCIDENT.md"], "NORR", "/runbook"),
    "Onboarding": (["docs/onboarding.md", "docs/getting-started.md", "docs/development.md", "DEVELOPMENT.md",
                    "CONTRIBUTING.md"], "OXRR", "/onboarding"),
    "Diagrams": (["docs/diagrams/*", "docs/architecture/*", "*.mmd", "*.mermaid", "*.drawio", "*.puml"], "OOXR", "/diagram"),
}
LEVEL = {"R": "Required", "X": "Recommended", "O": "Optional", "N": "N/A"}


def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def walk(repo):
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            yield os.path.relpath(os.path.join(root, f), repo).replace(os.sep, "/")


def last_change(repo, rel):
    ts = git(repo, "log", "-1", "--format=%ct", "--", rel)
    if ts.isdigit():
        return int(ts)
    try:
        return int(os.path.getmtime(os.path.join(repo, rel)))
    except OSError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--tier", choices=TIERS, help="override the detected maturity tier")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    files = list(walk(repo))
    stack = sorted({v for k, v in STACK.items() if os.path.exists(os.path.join(repo, k))})
    commits = git(repo, "rev-list", "--count", "HEAD")
    commits = int(commits) if commits.isdigit() else 0
    has_tests = any(fnmatch.fnmatch(f.lower(), p) for f in files for p in
                    ("*test*/*", "*_test.*", "*.test.*", "*.spec.*", "test_*.py", "tests/*", "*/tests/*"))
    has_ci = any(f.startswith((".github/workflows/", ".gitlab-ci", ".circleci/")) or f == "Jenkinsfile" for f in files)
    has_deploy = any(fnmatch.fnmatch(f, p) for f in files for p in
                     ("Dockerfile", "*/Dockerfile", "*.tf", "fly.toml", "vercel.json", "netlify.toml", "firebase.json",
                      "k8s/*", "helm/*", "app.yaml", "Procfile"))
    has_monitor = any(fnmatch.fnmatch(f, p) for f in files for p in
                      ("*sentry*", "*datadog*", "*prometheus*", "*grafana*", "alerts/*", "docs/monitoring/*"))
    if a.tier:
        tier = a.tier
    elif commits >= 200 and has_tests and has_ci and has_deploy and has_monitor:
        tier = "Production"
    elif commits >= 200 and has_tests and has_ci:
        tier = "Mature"
    elif commits >= 20:
        tier = "Active Development"
    else:
        tier = "Greenfield"
    ti = TIERS.index(tier)
    now = time.time()
    rows, gaps = [], []
    for name, (pats, levels, skill) in DOCS.items():
        level = LEVEL[levels[ti]]
        found = sorted({f for f in files for p in pats if fnmatch.fnmatch(f, p) or fnmatch.fnmatch(f.lower(), p.lower())})
        if found:
            dates = [d for d in (last_change(repo, f) for f in found[:50]) if d]
            newest = max(dates) if dates else None
            age = int((now - newest) / 86400) if newest else None
            status = "STALE" if age is not None and age >= 90 and name not in ("License", "Code of Conduct") else "PASS"
        else:
            age, status = None, ("MISSING" if level in ("Required", "Recommended") else "N/A" if level == "N/A" else "OPTIONAL-MISSING")
        rows.append({"doc": name, "level": level, "status": status, "files": found[:5], "found": len(found),
                     "age_days": age, "sub_skill": skill})
        if status in ("MISSING", "STALE") and skill:
            gaps.append(f"{status.lower()} {name}: run {skill}")
    scored = [r for r in rows if r["level"] in ("Required", "Recommended")]
    score = round(100 * sum(r["status"] == "PASS" for r in scored) / len(scored)) if scored else 100
    out = {"stack": stack, "commits": commits, "tests": has_tests, "ci": has_ci, "deploy_config": has_deploy,
           "monitoring": has_monitor, "tier": tier, "coverage_score": score, "inventory": rows, "actions": gaps}
    if a.json:
        print(json.dumps(out, indent=2))
        return
    print(f"Stack: {', '.join(stack) or 'unknown'}")
    print(f"Commits: {commits}  tests: {has_tests}  CI: {has_ci}  deploy config: {has_deploy}  monitoring: {has_monitor}")
    print(f"Tier: {tier}")
    print(f"Coverage score: {score}%  ({sum(r['status'] == 'PASS' for r in scored)}/{len(scored)} required+recommended PASS)\n")
    print(f"{'Document':16} {'Expected':12} {'Status':17} {'Age':>6}  Files")
    for r in rows:
        age = f"{r['age_days']}d" if r["age_days"] is not None else "-"
        more = f" (+{r['found'] - 5})" if r["found"] > 5 else ""
        print(f"{r['doc']:16} {r['level']:12} {r['status']:17} {age:>6}  {', '.join(r['files'])}{more}")
    if gaps:
        print("\nActions:")
        for g in gaps:
            print("  - " + g)


if __name__ == "__main__":
    sys.exit(main())
