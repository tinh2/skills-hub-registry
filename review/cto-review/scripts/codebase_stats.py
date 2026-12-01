#!/usr/bin/env python3
"""Codebase dimensions for the cto-review skill (Phase 1 reconnaissance).

Walks a repository (skipping vendored/build dirs) and reports: files and lines
of code per language, largest files (>500 lines by default), top-level
modules, test files vs source files (test-to-source ratio), direct
dependencies per manifest with their pinning strategy (exact / range /
latest), and which CI, infrastructure-as-code, container and monitoring
signals are present. Reads files only; never runs or fetches anything.
Python stdlib only.

Usage:
  codebase_stats.py [PATH] [--big N] [--json]
"""
import argparse, json, os, re, sys
from collections import Counter, defaultdict

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv", "__pycache__",
        "coverage", "target", ".dart_tool", "Pods", ".turbo", ".cache", ".gradle", ".idea", "bin", "obj"}
LANG = {".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
        ".py": "Python", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".java": "Java", ".kt": "Kotlin",
        ".swift": "Swift", ".dart": "Dart", ".php": "PHP", ".cs": "C#", ".c": "C", ".h": "C", ".cpp": "C++",
        ".scala": "Scala", ".ex": "Elixir", ".exs": "Elixir", ".vue": "Vue", ".svelte": "Svelte", ".sql": "SQL",
        ".tf": "Terraform"}
TEST = re.compile(r"(^|/)(tests?|__tests__|spec|e2e|integration_test)/|(_test|\.test|\.spec|_spec|Test|Tests)\.[a-z]+$|(^|/)test_[^/]+\.py$")
SIGNALS = {
    "CI": [".github/workflows", ".gitlab-ci.yml", "Jenkinsfile", ".circleci", "bitbucket-pipelines.yml", "azure-pipelines.yml"],
    "IaC": ["*.tf", "Pulumi.yaml", "cdk.json", "serverless.yml", "template.yaml", "cloudformation"],
    "Containers": ["Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yaml", "k8s", "helm"],
    "Env config": [".env.example", ".env.sample"],
    "Docs": ["README.md", "CONTRIBUTING.md", "docs", "adr"],
}
MONITOR = re.compile(r"sentry|datadog|newrelic|prometheus|opentelemetry|@opentelemetry|honeycomb|bugsnag|rollbar|pino|winston|structlog", re.I)


def pin_kind(v):
    v = str(v).strip()
    if v in ("*", "latest", "") or v.startswith(("git", "http", "file:", "workspace:", "link:")):
        return "latest/unpinned" if v in ("*", "latest", "") else "other"
    if re.match(r"^=?v?\d+(\.\d+)*([-+][\w.]+)?$", v):
        return "exact"
    return "range"


def manifests(root):
    out = {}
    def add(name, deps):
        out[name] = {"count": len(deps), "pinning": dict(Counter(pin_kind(v) for v in deps.values())), "deps": sorted(deps)}
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        rel = os.path.relpath(dirpath, root)
        for f in files:
            p = os.path.join(dirpath, f)
            name = os.path.normpath(os.path.join(rel, f))
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if f == "package.json":
                try:
                    j = json.loads(txt)
                except ValueError:
                    continue
                add(name, {**j.get("dependencies", {}), **j.get("devDependencies", {})})
            elif f == "requirements.txt":
                d = {}
                for l in txt.splitlines():
                    l = l.split("#")[0].strip()
                    if l and not l.startswith("-"):
                        m = re.match(r"([A-Za-z0-9_.\-\[\]]+)\s*(.*)", l)
                        d[m.group(1)] = (m.group(2).lstrip("=") if m.group(2).startswith("==") else m.group(2) or "*")
                add(name, d)
            elif f == "go.mod":
                add(name, dict(re.findall(r"^\s*([\w./\-]+)\s+(v[\w.\-+]+)", txt.split("require", 1)[-1], re.M)))
            elif f == "pubspec.yaml":
                d, cur = {}, None
                for l in txt.splitlines():
                    m = re.match(r"^(dependencies|dev_dependencies):", l)
                    if m:
                        cur = True; continue
                    if re.match(r"^\S", l):
                        cur = None
                    m2 = re.match(r"^  ([\w]+):\s*(.*)$", l)
                    if cur and m2:
                        d[m2.group(1)] = m2.group(2).strip().strip("'\"") or "other"
                add(name, d)
            elif f == "Cargo.toml":
                d, cur = {}, False
                for l in txt.splitlines():
                    if l.startswith("["):
                        cur = "dependencies" in l
                        continue
                    m = re.match(r'^([\w\-]+)\s*=\s*"([^"]*)"', l) or re.match(r'^([\w\-]+)\s*=\s*\{.*version\s*=\s*"([^"]*)"', l)
                    if cur and m:
                        d[m.group(1)] = m.group(2)
                add(name, d)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--big", type=int, default=500)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.path)
    langs = defaultdict(lambda: [0, 0])
    big, modules, monitor = [], Counter(), set()
    tests = src = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP and not (d.startswith(".") and d != ".github")]
        for f in files:
            ext = os.path.splitext(f)[1]
            if ext not in LANG:
                continue
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root)
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    txt = fh.read()
            except OSError:
                continue
            n = sum(1 for l in txt.splitlines() if l.strip())
            langs[LANG[ext]][0] += 1
            langs[LANG[ext]][1] += n
            if MONITOR.search(txt[:20000]):
                monitor.update(m.lower() for m in MONITOR.findall(txt[:20000]))
            if TEST.search(rel.replace(os.sep, "/")):
                tests += 1
            else:
                src += 1
                parts = rel.split(os.sep)
                modules["/".join(parts[:2]) if parts[0] in ("src", "lib", "apps", "packages", "services", "app") and len(parts) > 2 else parts[0] if len(parts) > 1 else "(root)"] += 1
            if n > a.big:
                big.append((n, rel))
    signals = {}
    for k, pats in SIGNALS.items():
        hits = []
        for pat in pats:
            if pat.startswith("*"):
                for dp, ds, fs in os.walk(root):
                    ds[:] = [d for d in ds if d not in SKIP]
                    if any(f.endswith(pat[1:]) for f in fs):
                        hits.append(pat); break
            elif os.path.exists(os.path.join(root, pat)):
                hits.append(pat)
        signals[k] = hits
    signals["Monitoring/logging libs"] = sorted(monitor)
    out = {
        "root": root,
        "languages": {k: {"files": v[0], "loc": v[1]} for k, v in sorted(langs.items(), key=lambda x: -x[1][1])},
        "total_files": sum(v[0] for v in langs.values()), "total_loc": sum(v[1] for v in langs.values()),
        "largest_files": [{"lines": n, "file": f} for n, f in sorted(big, reverse=True)[:25]],
        "modules": dict(modules.most_common()),
        "test_files": tests, "source_files": src, "test_to_source": round(tests / src, 2) if src else None,
        "manifests": manifests(root), "signals": signals,
    }
    if a.json:
        print(json.dumps(out, indent=2)); return 0
    print(f"{out['total_files']} code files, {out['total_loc']} non-blank LOC")
    for k, v in out["languages"].items():
        print(f"  {k:<11} {v['files']:>5} files {v['loc']:>8} LOC")
    print(f"Tests: {tests} test files / {src} source files (ratio {out['test_to_source']})")
    print(f"Modules ({len(modules)}): " + ", ".join(f"{m} ({c})" for m, c in modules.most_common(12)))
    print(f"Files over {a.big} lines: {len(big)}")
    for d in out["largest_files"][:10]:
        print(f"  {d['lines']:>6}  {d['file']}")
    for name, m in out["manifests"].items():
        print(f"Manifest {name}: {m['count']} direct deps, pinning {m['pinning']}")
    for k, v in signals.items():
        print(f"{k}: {', '.join(v) if v else 'none found'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
