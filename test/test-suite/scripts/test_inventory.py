#!/usr/bin/env python3
"""Test inventory and scoring helper for the test-suite skill.

Walks a project, finds test files and test-tool configs, classifies each
test file into a category (unit, integration, e2e, load, visual, contract,
accessibility, snapshot, smoke) by path and content indicators, counts test
cases per file, counts source files, lists source files with no matching
test file, and computes the weighted overall health score from 0-10
category scores you pass in. Python stdlib only; reads files, runs nothing.

Usage:
  test_inventory.py [PATH] [--json] [--scores unit=6,integration=3,...]
"""
import argparse
import json
import os
import re
import sys

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv",
        "__pycache__", "coverage", "target", ".dart_tool", "Pods", ".turbo", ".cache"}
SRC_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".py", ".go", ".rs", ".dart", ".rb", ".java",
            ".kt", ".cs", ".swift", ".vue", ".svelte"}
TEST_NAME = re.compile(r"(\.(test|spec|e2e|cy)\.[a-z]+$|^test_.*\.py$|_test\.(py|go|dart|rb)$|Tests?\.(java|kt|cs|swift)$|_spec\.rb$)")
TEST_DIRS = {"test", "tests", "__tests__", "spec", "e2e", "cypress", "integration_test", "playwright",
             "k6", "locust", "artillery", "load-test", "contract", "pact"}
CONFIGS = ["jest.config", "vitest.config", "pytest.ini", "playwright.config", "cypress.config", ".mocharc",
           ".nycrc", ".coveragerc", "codecov.yml", "lcov.info", "backstop.json", ".percy.yml",
           "chromatic.config", "pact-config", "dredd.yml", ".spectral.yaml", "lighthouserc", ".axe.json",
           "pa11y.json"]
CASE = re.compile(r"^\s*(?:it|test|specify)(?:\.each\([^)]*\))?\s*\(|^\s*(?:async\s+)?def\s+test_\w*|"
                  r"^\s*func\s+Test\w*\(|^\s*testWidgets\s*\(|^\s*(?:@Test|\[Fact\]|\[Test\])|^\s*#\[test\]",
                  re.M)
# order matters: first match wins
RULES = [
    ("load", re.compile(r"k6/|from ['\"]k6|locust|artillery|autocannon", re.I)),
    ("accessibility", re.compile(r"axe-core|@axe-core|jest-axe|pa11y|toHaveNoViolations|checkA11y|lighthouse", re.I)),
    ("visual", re.compile(r"toHaveScreenshot|toMatchImageSnapshot|percy|chromatic|backstop|matchesGoldenFile", re.I)),
    ("contract", re.compile(r"@pact-foundation|pact\b|dredd|openapi.*valid|schemathesis", re.I)),
    ("e2e", re.compile(r"@playwright/test|cypress|\bcy\.|page\.goto|integration_test|detox|selenium|webdriver", re.I)),
    ("integration", re.compile(r"supertest|request\(app\)|testcontainers|TestClient\(|httptest\.|"
                               r"prisma\.|knex|sqlalchemy|\bdb\.|database", re.I)),
    ("snapshot", re.compile(r"toMatchSnapshot|toMatchInlineSnapshot|snapshot", re.I)),
    ("smoke", re.compile(r"smoke|health(check)?\b", re.I)),
]
WEIGHTS = {"unit": .30, "integration": .25, "e2e": .20, "load": .05, "visual": .05, "contract": .05,
           "accessibility": .10}


def classify(rel, text):
    low = rel.lower()
    for cat, key in (("e2e", "e2e"), ("load", "load"), ("contract", "contract"), ("visual", "visual"),
                     ("accessibility", "a11y"), ("integration", "integration")):
        if key in low:
            return cat
    for cat, rx in RULES:
        if rx.search(text):
            return cat
    return "unit"


def stem(name):
    n = re.sub(r"\.(test|spec|e2e|cy)(?=\.)", "", name)
    n = re.sub(r"^test_|_test(?=\.)|_spec(?=\.)|Tests?(?=\.)", "", n)
    return os.path.splitext(n)[0].lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--scores", help="category=score pairs (0-10) for the weighted overall score")
    a = ap.parse_args()
    root = os.path.abspath(a.path)
    tests, sources, configs, dirs = [], [], [], set()
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        rel_dir = os.path.relpath(dp, root)
        parts = set(rel_dir.split(os.sep))
        for d in dn:
            if d in TEST_DIRS or d in ("__snapshots__", ".storybook"):
                dirs.add(os.path.join(rel_dir, d).lstrip("./"))
        for f in fn:
            rel = os.path.normpath(os.path.join(rel_dir, f))
            if any(f.startswith(c) for c in CONFIGS):
                configs.append(rel)
            ext = os.path.splitext(f)[1]
            if ext not in SRC_EXTS or ".config." in f or f.endswith(".d.ts"):
                continue
            if TEST_NAME.search(f) or (parts & TEST_DIRS and ext in SRC_EXTS):
                try:
                    text = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                tests.append({"file": rel, "category": classify(rel, text), "cases": len(CASE.findall(text))})
            else:
                sources.append(rel)
    cats = {}
    for t in tests:
        c = cats.setdefault(t["category"], {"files": 0, "cases": 0})
        c["files"] += 1
        c["cases"] += t["cases"]
    tested = {stem(os.path.basename(t["file"])) for t in tests}
    untested = [s for s in sources if stem(os.path.basename(s)) not in tested
                and not os.path.basename(s).startswith(("index.", "__init__", "main."))]
    out = {"root": root, "source_files": len(sources), "test_files": len(tests),
           "test_cases": sum(t["cases"] for t in tests), "categories": cats,
           "missing_categories": [c for c in WEIGHTS if c not in cats],
           "test_dirs": sorted(dirs), "configs": sorted(configs),
           "source_files_without_test": untested, "tests": tests}
    if a.scores:
        sc = {k.strip(): float(v) for k, v in (p.split("=") for p in a.scores.split(","))}
        for c in WEIGHTS:
            if c not in cats:
                sc[c] = 0.0  # zero tests means zero score
        out["scores"] = sc
        out["overall"] = round(sum(WEIGHTS[c] * sc.get(c, 0) for c in WEIGHTS), 2)
    if a.json:
        print(json.dumps(out, indent=2))
        return
    print(f"Source files: {len(sources)}  Test files: {len(tests)}  Test cases: {out['test_cases']}")
    print(f"{'Category':<14}{'Files':>6}{'Cases':>7}")
    for c in list(WEIGHTS) + ["snapshot", "smoke"]:
        v = cats.get(c, {"files": 0, "cases": 0})
        print(f"{c:<14}{v['files']:>6}{v['cases']:>7}")
    print("Missing categories:", ", ".join(out["missing_categories"]) or "none")
    print("Configs:", ", ".join(out["configs"]) or "none")
    print(f"Source files without a matching test ({len(untested)}):")
    for s in untested[:20]:
        print("  " + s)
    if len(untested) > 20:
        print(f"  ... {len(untested) - 20} more (use --json)")
    if "overall" in out:
        print(f"Overall weighted score: {out['overall']}/10")


if __name__ == "__main__":
    sys.exit(main())
