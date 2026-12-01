#!/usr/bin/env python3
"""Collect confirmable README facts from a project, for the readme skill.

Reads manifests (package.json, pyproject.toml, Cargo.toml, pubspec.yaml,
go.mod), env templates, CI/deploy files and test files, and prints only what
the files actually say. Python stdlib only, no network, never reads real
.env files (only .env.example / .env.template / .env.sample).

Usage:
  project_facts.py [PROJECT_DIR] [--json]
  project_facts.py --check-tables README.md   # verify every table row has the header's column count
"""
import argparse
import json
import os
import re
import sys

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None

SKIP = {".git", "node_modules", "vendor", "dist", "build", ".next", "target", ".venv", "venv",
        "__pycache__", ".dart_tool", "Pods", "coverage", ".turbo"}
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|spec|integration_test|e2e|cypress)/|([._-](test|spec)\.[a-z]+$)|(^|/)test_[^/]+\.py$|_test\.(go|dart)$")
CI_FILES = [".github/workflows", ".gitlab-ci.yml", ".circleci", "Jenkinsfile", "azure-pipelines.yml", "bitbucket-pipelines.yml"]
DEPLOY_FILES = ["Dockerfile", "docker-compose.yml", "compose.yaml", "serverless.yml", "app.yaml", "fly.toml",
                "vercel.json", "netlify.toml", "render.yaml", "firebase.json", "terraform", "Procfile", "railway.json"]
ENV_TEMPLATES = [".env.example", ".env.template", ".env.sample", ".env.dist"]


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def from_package_json(root):
    t = read(os.path.join(root, "package.json"))
    if t is None:
        return None
    d = json.loads(t)
    repo = d.get("repository")
    return {
        "manifest": "package.json", "name": d.get("name"), "version": d.get("version"),
        "description": d.get("description"), "license": d.get("license"),
        "repository": repo.get("url") if isinstance(repo, dict) else repo, "homepage": d.get("homepage"),
        "runtime": {k: v for k, v in (d.get("engines") or {}).items()} or None,
        "package_manager": d.get("packageManager"),
        "scripts": d.get("scripts") or {}, "dependencies": sorted((d.get("dependencies") or {})),
        "dev_dependencies": sorted((d.get("devDependencies") or {})),
        "workspaces": d.get("workspaces"),
    }


def from_toml(root, fname):
    t = read(os.path.join(root, fname))
    if t is None or tomllib is None:
        return None
    d = tomllib.loads(t)
    if fname == "Cargo.toml":
        p = d.get("package", {})
        return {"manifest": fname, "name": p.get("name"), "version": p.get("version"), "description": p.get("description"),
                "license": p.get("license"), "repository": p.get("repository"), "homepage": p.get("homepage"),
                "runtime": {"rust": p.get("rust-version")} if p.get("rust-version") else None,
                "dependencies": sorted(d.get("dependencies", {})), "dev_dependencies": sorted(d.get("dev-dependencies", {})),
                "workspace_members": d.get("workspace", {}).get("members")}
    p = d.get("project", {}) or d.get("tool", {}).get("poetry", {})
    deps = p.get("dependencies", [])
    names = sorted(re.split(r"[<>=!~;\[ ]", x, maxsplit=1)[0] for x in deps) if isinstance(deps, list) else sorted(k for k in deps if k != "python")
    lic = p.get("license")
    return {"manifest": fname, "name": p.get("name"), "version": p.get("version"), "description": p.get("description"),
            "license": lic.get("text") if isinstance(lic, dict) else lic,
            "repository": (p.get("urls") or {}).get("Repository") or p.get("repository"), "homepage": (p.get("urls") or {}).get("Homepage") or p.get("homepage"),
            "runtime": {"python": p.get("requires-python") or (p.get("dependencies", {}) if isinstance(p.get("dependencies"), dict) else {}).get("python")},
            "scripts": p.get("scripts") or {}, "dependencies": names}


def from_pubspec(root):
    t = read(os.path.join(root, "pubspec.yaml"))
    if t is None:
        return None
    top = dict(re.findall(r"^(name|version|description|homepage|repository):\s*['\"]?(.*?)['\"]?\s*$", t, re.M))

    def block(key):
        m = re.search(rf"^{key}:\s*\n((?:[ \t]+.*\n?|\s*\n)*)", t, re.M)
        return sorted(set(re.findall(r"^  ([A-Za-z_]\w*):", m.group(1), re.M))) if m else []
    sdk = re.search(r"^\s+sdk:\s*['\"]?([^'\"\n]+)", t, re.M)
    flutter = re.search(r"^\s+flutter:\s*['\"]?([<>=^\d][^'\"\n]*)", t, re.M)
    return {"manifest": "pubspec.yaml", **top, "runtime": {"dart": sdk.group(1) if sdk else None, "flutter": flutter.group(1) if flutter else None},
            "dependencies": [d for d in block("dependencies") if d != "flutter"], "dev_dependencies": block("dev_dependencies")}


def from_gomod(root):
    t = read(os.path.join(root, "go.mod"))
    if t is None:
        return None
    mod = re.search(r"^module\s+(\S+)", t, re.M)
    go = re.search(r"^go\s+(\S+)", t, re.M)
    reqs = re.findall(r"^\s*([\w./-]+\.[\w./-]+)\s+v[\w.\-+]+(?!\s*// indirect)\s*$", t, re.M)
    return {"manifest": "go.mod", "name": mod.group(1) if mod else None, "runtime": {"go": go.group(1) if go else None}, "dependencies": sorted(set(reqs))}


def license_file(root):
    for f in sorted(os.listdir(root)):
        if re.match(r"(?i)^(license|licence|copying)(\.|$)", f):
            head = (read(os.path.join(root, f)) or "")[:400]
            for name, pat in [("MIT", r"MIT License"), ("Apache-2.0", r"Apache License"), ("GPL-3.0", r"GNU GENERAL PUBLIC LICENSE\s+Version 3"),
                              ("BSD", r"BSD"), ("MPL-2.0", r"Mozilla Public License"), ("ISC", r"ISC License")]:
                if re.search(pat, head, re.I):
                    return {"file": f, "detected": name}
            return {"file": f, "detected": None}
    return None


def env_vars(root):
    out = {}
    for f in ENV_TEMPLATES:
        t = read(os.path.join(root, f))
        if t is not None:
            out[f] = re.findall(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=", t, re.M)
    return out


def walk_counts(root):
    tests, langs = 0, {}
    test_dirs = set()
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
            ext = os.path.splitext(f)[1]
            if ext in (".ts", ".tsx", ".js", ".jsx", ".py", ".dart", ".go", ".rs", ".kt", ".swift", ".java", ".rb"):
                langs[ext] = langs.get(ext, 0) + 1
                if TEST_RE.search(rel):
                    tests += 1
                    test_dirs.add(rel.split("/")[0])
    return tests, sorted(test_dirs), dict(sorted(langs.items(), key=lambda x: -x[1]))


def facts(root):
    manifests = [m for m in (from_package_json(root), from_toml(root, "pyproject.toml"), from_toml(root, "Cargo.toml"),
                             from_pubspec(root), from_gomod(root)) if m]
    tests, test_dirs, langs = walk_counts(root)
    present = lambda names: [n for n in names if os.path.exists(os.path.join(root, n))]
    wf = os.path.join(root, ".github", "workflows")
    return {
        "root": os.path.abspath(root),
        "manifests": manifests,
        "license_file": license_file(root),
        "top_level_dirs": sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in SKIP and not d.startswith(".")),
        "existing_docs": present(["README.md", "CONTRIBUTING.md", "CHANGELOG.md", "docs", "Makefile"]),
        "env_templates": env_vars(root),
        "ci": present(CI_FILES), "github_workflows": sorted(os.listdir(wf)) if os.path.isdir(wf) else [],
        "deploy": present(DEPLOY_FILES),
        "source_files_by_ext": langs, "test_files": tests, "test_roots": test_dirs,
    }


def check_tables(path):
    lines = (read(path) or "").splitlines()
    problems, header = [], None
    in_code = False
    cells = lambda s: len([c for c in re.split(r"(?<!\\)\|", s.strip().strip("|"))])
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line.lstrip().startswith("|"):
            header = None
            continue
        if header is None:
            header = cells(line)
            continue
        n = cells(line)
        if n != header:
            problems.append(f"{path}:{i}: {n} cells, header has {header}")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check-tables", metavar="MARKDOWN")
    args = ap.parse_args()
    if args.check_tables:
        probs = check_tables(args.check_tables)
        print("\n".join(probs) if probs else "All tables consistent.")
        sys.exit(1 if probs else 0)
    f = facts(args.root)
    if args.json:
        json.dump(f, sys.stdout, indent=2)
        print()
        return
    for m in f["manifests"]:
        print(f"[{m['manifest']}]")
        for k in ("name", "version", "description", "license", "repository", "homepage", "package_manager"):
            if m.get(k):
                print(f"  {k}: {m[k]}")
        if m.get("runtime") and any(m["runtime"].values()):
            print("  runtime: " + ", ".join(f"{k} {v}" for k, v in m["runtime"].items() if v))
        if m.get("scripts"):
            print("  scripts:")
            for k, v in m["scripts"].items():
                print(f"    {k}: {v}")
        if m.get("dependencies"):
            print(f"  dependencies ({len(m['dependencies'])}): " + ", ".join(m["dependencies"]))
        if m.get("dev_dependencies"):
            print(f"  dev dependencies ({len(m['dev_dependencies'])}): " + ", ".join(m["dev_dependencies"]))
    if not f["manifests"]:
        print("No recognised manifest found.")
    lf = f["license_file"]
    print(f"\nLicense file: {lf['file']} ({lf['detected'] or 'type not detected'})" if lf else "\nLicense file: none")
    print("Top-level dirs: " + ", ".join(f["top_level_dirs"]))
    print("Existing docs: " + (", ".join(f["existing_docs"]) or "none"))
    for name, keys in f["env_templates"].items():
        print(f"Env vars in {name}: " + ", ".join(keys))
    print("CI: " + (", ".join(f["ci"] + f["github_workflows"]) or "none"))
    print("Deploy config: " + (", ".join(f["deploy"]) or "none"))
    print("Source files: " + ", ".join(f"{k} {v}" for k, v in f["source_files_by_ext"].items()))
    print(f"Test files: {f['test_files']}" + (f" (under {', '.join(f['test_roots'])})" if f["test_roots"] else ""))


if __name__ == "__main__":
    main()
