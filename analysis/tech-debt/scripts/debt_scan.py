#!/usr/bin/env python3
"""Mechanical debt inventory for the tech-debt skill.

Covers the counting parts of Phases 1, 2 and 4:
  - codebase size: source files, lines, test files vs. source files,
    first commit date and contributor count (read-only git)
  - debt markers (TODO, FIXME, HACK, WORKAROUND, XXX, TEMP, KLUDGE) with
    category, and with --blame the author and age of each line
  - lint/type suppressions (eslint-disable, noqa, nolint, @ts-ignore,
    @ts-expect-error, `as any`, `type: ignore`, @SuppressWarnings)
  - churn: commits per file in the last N days (default 90), top 20
  - complexity: per-function cyclomatic estimate (exact AST count for
    Python, branch-keyword count for brace languages), functions > 15
  - duplicated blocks: identical 10+ line windows (whitespace-normalised)
    in 2+ places
Dependency freshness and CVEs are out of scope (use the package manager).
No network. Python stdlib only.

Usage:
  debt_scan.py [PATH] [--days 90] [--blame] [--min-dup 10] [--json]
"""
import argparse
import ast
import collections
import hashlib
import json
import os
import re
import subprocess
import time

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv", "__pycache__",
        "target", ".dart_tool", "Pods", "coverage", ".cache", ".turbo", "generated"}
SRC = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".java", ".kt", ".swift", ".dart",
       ".rb", ".php", ".cs", ".c", ".cc", ".cpp", ".h", ".scala", ".vue", ".svelte"}
MARKER = re.compile(r"(?:#|//|/\*|\*|<!--|--)\s*\b(TODO|FIXME|HACK|WORKAROUND|XXX|TEMP|TEMPORARY|KLUDGE)\b[:(\s]?(.*)")
CATEGORY = {"FIXME": "bug", "TODO": "missing feature", "HACK": "code quality", "WORKAROUND": "code quality",
            "KLUDGE": "code quality", "XXX": "code quality", "TEMP": "temporary", "TEMPORARY": "temporary"}
SUPPRESS = re.compile(r"(eslint-disable(?:-next-line|-line)?[^\n*]*|#\s*noqa[^\n]*|//\s*nolint[^\n]*|@ts-ignore|"
                      r"@ts-expect-error|\bas any\b|type:\s*ignore[^\n]*|@SuppressWarnings\([^)]*\)|"
                      r"#\[allow\([^)]*\)\]|// ignore_for_file:[^\n]*|// ignore:[^\n]*)")
BRANCH = re.compile(r"\b(if|for|while|case|catch|elif|except|guard)\b|&&|\|\||\?\?|\?(?![.:])")
FUNC = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?(?:function\s+(\w+)|(?:public|private|protected|static|final|override|\s)*"
                  r"(?:func|fun|fn|def)\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>|"
                  r"(?:public|private|protected|static|\s)+[\w<>\[\],\s]+\s+(\w+)\s*\([^;]*\)\s*\{)")
TEST = re.compile(r"(^|/)(tests?|__tests__|spec)/|[._-](test|spec)\.\w+$|(^|/)test_[^/]+\.py$|_test\.(go|py|dart)$")


def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=120).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def sources(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in files:
            if os.path.splitext(f)[1] in SRC:
                yield os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")


def py_complexity(text):
    out = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            c = 1
            for n in ast.walk(node):
                if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp,
                                  ast.comprehension, ast.Assert, ast.With)):
                    c += 1 if not isinstance(n, ast.With) else 0
                elif isinstance(n, ast.BoolOp):
                    c += len(n.values) - 1
                elif hasattr(ast, "match_case") and isinstance(n, ast.match_case):
                    c += 1
            out.append((node.name, node.lineno, c, (node.end_lineno or node.lineno) - node.lineno + 1))
    return out


def brace_complexity(lines):
    out, cur = [], None
    depth = 0
    for i, line in enumerate(lines, 1):
        code = re.sub(r"//.*|\"(?:\\.|[^\"])*\"|'(?:\\.|[^'])*'", "", line)
        m = FUNC.match(line)
        if m and cur is None and "{" in code + (lines[i] if i < len(lines) else ""):
            cur = [next(g for g in m.groups() if g), i, 1, depth]
        if cur is not None:
            cur[2] += len(BRANCH.findall(code))
        depth += code.count("{") - code.count("}")
        if cur is not None and depth <= cur[3] and "}" in code and i > cur[1]:
            out.append((cur[0], cur[1], cur[2], i - cur[1] + 1))
            cur = None
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--blame", action="store_true", help="add author/age to each marker (slower)")
    ap.add_argument("--min-dup", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.path)
    files = sorted(sources(root))
    total_lines, tests = 0, 0
    markers, supps, funcs = [], [], []
    windows = collections.defaultdict(list)
    normed = {}
    for rel in files:
        try:
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        lines = text.splitlines()
        total_lines += len(lines)
        is_test = bool(TEST.search(rel))
        tests += is_test
        for i, line in enumerate(lines, 1):
            m = MARKER.search(line)
            if m:
                markers.append({"file": rel, "line": i, "marker": m.group(1), "category": CATEGORY[m.group(1)],
                                "text": m.group(2).strip()[:120]})
            for s in SUPPRESS.findall(line):
                supps.append({"file": rel, "line": i, "rule": s.strip()[:80]})
        if not is_test:
            fx = py_complexity(text) if rel.endswith(".py") else brace_complexity(lines)
            for name, ln, c, n in fx or []:
                funcs.append({"function": name, "file": rel, "line": ln, "complexity": c, "lines": n})
            norm = [re.sub(r"\s+", " ", l).strip() for l in lines]
            normed[rel] = norm
            for i in range(0, max(0, len(norm) - a.min_dup + 1)):
                win = norm[i:i + a.min_dup]
                if sum(1 for l in win if len(l) > 3) < a.min_dup * 0.8:
                    continue
                h = hashlib.sha1("\n".join(win).encode()).hexdigest()
                windows[h].append((rel, i))
    # a match starts where the previous window pair did not also match; extend it to full length
    pairs = set()
    for locs in windows.values():
        for x in range(len(locs)):
            for y in range(x + 1, min(len(locs), 6)):
                pairs.add((locs[x], locs[y]))
    merged = []
    for (fa, la), (fb, lb) in sorted(pairs):
        if ((fa, la - 1), (fb, lb - 1)) in pairs or (fa == fb and abs(la - lb) < a.min_dup):
            continue
        na, nb, n = normed[fa], normed[fb], a.min_dup
        while la + n < len(na) and lb + n < len(nb) and na[la + n] == nb[lb + n]:
            n += 1
        merged.append({"locations": [f"{fa}:{la + 1}", f"{fb}:{lb + 1}"], "lines": n})
    merged.sort(key=lambda d: -d["lines"])
    if a.blame:
        now = time.time()
        for m in markers[:300]:
            out = git(root, "blame", "--line-porcelain", "-L", f"{m['line']},{m['line']}", "--", m["file"])
            au = re.search(r"^author (.+)$", out, re.M)
            ts = re.search(r"^author-time (\d+)$", out, re.M)
            m["author"] = au.group(1) if au else None
            m["age_days"] = int((now - int(ts.group(1))) / 86400) if ts else None
    churn = collections.Counter()
    authors = collections.defaultdict(set)
    log = git(root, "log", f"--since={a.days}.days", "--name-only", "--format=@@%an", "--", ".")
    who = None
    for line in log.splitlines():
        if line.startswith("@@"):
            who = line[2:]
        elif line.strip() and os.path.splitext(line)[1] in SRC:
            churn[line] += 1
            authors[line].add(who)
    prefix = git(root, "rev-parse", "--show-prefix").strip()
    first = git(root, "log", "--reverse", "--format=%cs").split("\n", 1)[0]
    contributors = len([l for l in git(root, "shortlog", "-sn", "HEAD").splitlines() if l.strip()])
    cx = {f["file"] + ":" + str(f["line"]): f["complexity"] for f in funcs}
    hot = []
    for path, n in churn.most_common(20):
        rel = path[len(prefix):] if prefix and path.startswith(prefix) else path
        fc = [f["complexity"] for f in funcs if f["file"] == rel]
        hot.append({"file": rel, "commits": n, "authors": len(authors[path]),
                    "max_complexity": max(fc) if fc else None})
    complex_fns = sorted(funcs, key=lambda f: -f["complexity"])
    file_avg = collections.defaultdict(list)
    for f in funcs:
        file_avg[f["file"]].append(f["complexity"])
    out = {
        "overview": {"source_files": len(files) - tests, "test_files": tests, "lines": total_lines,
                     "first_commit": first or None, "contributors": contributors},
        "markers": markers, "marker_counts": dict(collections.Counter(m["marker"] for m in markers)),
        "suppressions": supps, "churn_top20": hot,
        "complex_functions": [f for f in complex_fns if f["complexity"] > 15][:20],
        "complex_files": sorted([{"file": k, "avg": round(sum(v) / len(v), 1)} for k, v in file_avg.items()
                                 if sum(v) / len(v) > 10], key=lambda x: -x["avg"]),
        "duplicates": merged[:30], "complexity_estimated_for": len(cx),
    }
    if a.json:
        print(json.dumps(out, indent=2))
        return
    o = out["overview"]
    print(f"Source files: {o['source_files']}  test files: {o['test_files']}  lines: {o['lines']}  "
          f"first commit: {o['first_commit']}  contributors: {o['contributors']}")
    print(f"\nMarkers ({len(markers)}): " + ", ".join(f"{k}={v}" for k, v in out["marker_counts"].items()))
    for m in markers[:40]:
        extra = f"  [{m.get('author')}, {m.get('age_days')}d]" if a.blame else ""
        print(f"  {m['marker']:10} {m['category']:16} {m['file']}:{m['line']}  {m['text']}{extra}")
    print(f"\nSuppressions ({len(supps)}):")
    for s in supps[:30]:
        print(f"  {s['file']}:{s['line']}  {s['rule']}")
    print(f"\nChurn, last {a.days} days (top 20):")
    for h in hot:
        print(f"  {h['commits']:4} commits  {h['authors']} authors  max cx {h['max_complexity']}  {h['file']}")
    print(f"\nFunctions with complexity > 15 ({len(out['complex_functions'])}):")
    for f in out["complex_functions"]:
        print(f"  cx {f['complexity']:3}  {f['lines']:4} lines  {f['function']}  {f['file']}:{f['line']}")
    if out["complex_files"]:
        print("Files with average complexity > 10: " + ", ".join(f"{x['file']} ({x['avg']})" for x in out["complex_files"]))
    print(f"\nDuplicated blocks ({len(merged)}):")
    for d in merged[:30]:
        print(f"  {d['lines']} lines: " + "  ".join(d["locations"]))


if __name__ == "__main__":
    main()
