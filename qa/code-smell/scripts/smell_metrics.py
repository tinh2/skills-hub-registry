#!/usr/bin/env python3
"""Deterministic size metrics for the code-smell skill.

Walks a source tree and reports, per file: logic lines (no blanks, comments
or imports), function lengths, parameter counts and long message chains.
Optionally adds git churn and co-change pairs. Python stdlib only, no network.

Usage:
  smell_metrics.py [PATH ...] [--json] [--git] [--top N]
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
from collections import Counter
from itertools import combinations

EXTS = {
    ".py": "py", ".js": "c", ".jsx": "c", ".ts": "c", ".tsx": "c", ".mjs": "c",
    ".java": "c", ".kt": "c", ".swift": "c", ".go": "c", ".rs": "c", ".cs": "c",
    ".dart": "c", ".c": "c", ".cc": "c", ".cpp": "c", ".h": "c", ".php": "c",
    ".scala": "c", ".rb": "rb",
}
SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", "out", ".next", "target",
    "__pycache__", ".venv", "venv", "coverage", ".dart_tool", "Pods", "generated",
}
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|spec)(/|$)|[._-](test|spec)\.[a-z]+$|^test_.*\.py$")
GEN_RE = re.compile(r"\.(g|freezed|pb|min)\.[a-z]+$|_pb2\.py$")
IMPORT_RE = re.compile(r"^\s*(import |from \S+ import |#include|using |require\(|package |use )")
CHAIN_RE = re.compile(r"(?:\.\s*[A-Za-z_]\w*\s*\([^()]*\)){3,}")
C_FUNC_RE = re.compile(
    r"^\s*(?:export\s+)?(?:default\s+)?(?:public|private|protected|internal|static|async|override|final|func|fun|fn|function|def|\s)*"
    r"\s*(?:[\w<>\[\],?*&: ]+\s+)?([A-Za-z_]\w*)\s*\(([^)]*)\)\s*(?:[:\-]>?\s*[\w<>\[\],?.| ]+)?\s*(?:throws\s+\w+\s*)?\{\s*$"
)
ARROW_RE = re.compile(r"^\s*(?:export\s+)?(?:const|let)\s+([A-Za-z_]\w*)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*(?::[^=]+)?=>\s*\{\s*$")
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "else", "do", "when", "match"}


def logic_lines(lines, lang):
    out, in_block = 0, False
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        if lang == "c":
            if in_block:
                if "*/" in s:
                    in_block = False
                continue
            if s.startswith("/*"):
                in_block = "*/" not in s
                continue
            if s.startswith("//"):
                continue
        elif s.startswith("#"):
            continue
        if IMPORT_RE.match(raw):
            continue
        out += 1
    return out


def count_params(sig):
    sig = re.sub(r"<[^<>]*>", "", sig).strip()
    if not sig:
        return 0
    parts = [p.strip() for p in sig.split(",") if p.strip()]
    return len([p for p in parts if p not in ("self", "cls", "this")])


def py_functions(text):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            a = node.args
            names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
            names = [n for n in names if n not in ("self", "cls")]
            params = len(names) + (1 if a.vararg else 0) + (1 if a.kwarg else 0)
            length = (node.end_lineno or node.lineno) - node.lineno + 1
            out.append({"name": node.name, "line": node.lineno, "lines": length, "params": params})
    return out


def brace_functions(lines):
    out = []
    for i, raw in enumerate(lines):
        m = C_FUNC_RE.match(raw) or ARROW_RE.match(raw)
        if not m or m.group(1) in KEYWORDS:
            continue
        depth, end = 0, None
        for j in range(i, len(lines)):
            code = re.sub(r"(\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|//.*$)", "", lines[j])
            depth += code.count("{") - code.count("}")
            if depth <= 0 and j > i or (depth == 0 and "}" in code and j == i):
                end = j
                break
        if end is None:
            continue
        out.append({"name": m.group(1), "line": i + 1, "lines": end - i + 1, "params": count_params(m.group(2))})
    return out


def severity(kind, n):
    if kind == "method":
        return "Crit" if n > 200 else "High" if n > 100 else "Med" if n > 50 else None
    if kind == "file":
        return "Crit" if n > 1200 else "High" if n > 800 else "Med" if n > 500 else None
    if kind == "params":
        return "High" if n > 7 else "Med" if n >= 6 else "Low" if n == 5 else None
    if kind == "chain":
        return "High" if n >= 5 else "Med" if n == 4 else "Low" if n == 3 else None
    return None


def scan_file(path, rel, lang):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        return {"file": rel, "error": str(exc)}
    lines = text.splitlines()
    funcs = py_functions(text) if lang == "py" else brace_functions(lines)
    chains = []
    for i, raw in enumerate(lines):
        for m in CHAIN_RE.finditer(raw):
            links = len(re.findall(r"\.\s*[A-Za-z_]\w*\s*\(", m.group(0)))
            if links >= 3:
                chains.append({"line": i + 1, "links": links})
    return {"file": rel, "lang": lang, "logic_lines": logic_lines(lines, lang), "functions": funcs, "chains": chains}


def walk(paths, include_tests):
    for root in paths:
        if os.path.isfile(root):
            yield root, root
            continue
        for d, dirs, files in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith("."))
            for f in sorted(files):
                full = os.path.join(d, f)
                rel = os.path.relpath(full, root)
                if not include_tests and TEST_RE.search(rel.replace(os.sep, "/")):
                    continue
                if GEN_RE.search(f):
                    continue
                yield full, rel


def git_churn(cwd, top):
    try:
        out = subprocess.run(["git", "log", "--format=format:@@", "--name-only", "-n", "2000"],
                             cwd=cwd, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    churn, pairs = Counter(), Counter()
    for block in out.split("@@"):
        files = sorted({f for f in block.split("\n") if f.strip() and os.path.splitext(f)[1] in EXTS})
        churn.update(files)
        if 2 <= len(files) <= 15:
            pairs.update(combinations(files, 2))
    return {
        "churn": [{"file": f, "commits": n} for f, n in churn.most_common(top)],
        "co_change": [{"files": list(p), "commits": n} for p, n in pairs.most_common(top) if n >= 3],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--git", action="store_true", help="add churn and co-change from git history")
    ap.add_argument("--include-tests", action="store_true")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    results = []
    for full, rel in walk(args.paths, args.include_tests):
        lang = EXTS.get(os.path.splitext(full)[1])
        if lang:
            results.append(scan_file(full, rel, lang))
    findings = []
    for r in results:
        if "error" in r:
            continue
        s = severity("file", r["logic_lines"])
        if s:
            findings.append({"smell": "God class/module", "severity": s, "where": r["file"], "value": r["logic_lines"]})
        for f in r["functions"]:
            s = severity("method", f["lines"])
            if s:
                findings.append({"smell": "Long method", "severity": s, "where": f"{r['file']}:{f['line']} {f['name']}", "value": f["lines"]})
            s = severity("params", f["params"])
            if s:
                findings.append({"smell": "Long parameter list", "severity": s, "where": f"{r['file']}:{f['line']} {f['name']}", "value": f["params"]})
        for c in r["chains"]:
            s = severity("chain", c["links"])
            if s:
                findings.append({"smell": "Message chain", "severity": s, "where": f"{r['file']}:{c['line']}", "value": c["links"]})
    rank = {"Crit": 0, "High": 1, "Med": 2, "Low": 3}
    findings.sort(key=lambda x: (rank[x["severity"]], -x["value"]))
    funcs = [(f, r["file"]) for r in results if "functions" in r for f in r["functions"]]
    summary = {
        "files_scanned": len(results),
        "avg_function_lines": round(sum(f["lines"] for f, _ in funcs) / len(funcs), 1) if funcs else 0,
        "longest_function": max(({"name": f["name"], "lines": f["lines"], "where": f"{p}:{f['line']}"} for f, p in funcs), key=lambda x: x["lines"], default=None),
        "largest_files": sorted(({"file": r["file"], "logic_lines": r["logic_lines"]} for r in results if "logic_lines" in r), key=lambda x: -x["logic_lines"])[: args.top],
        "deepest_chain": max(({"where": f"{r['file']}:{c['line']}", "links": c["links"]} for r in results if "chains" in r for c in r["chains"]), key=lambda x: x["links"], default=None),
    }
    report = {"summary": summary, "findings": findings}
    if args.git:
        report["git"] = git_churn(args.paths[0] if os.path.isdir(args.paths[0]) else ".", args.top)

    if args.json:
        json.dump(report, sys.stdout, indent=2)
        print()
        return
    print(f"Files scanned: {summary['files_scanned']} | size findings: {len(findings)}")
    print(f"Average function length: {summary['avg_function_lines']} lines")
    if summary["longest_function"]:
        lf = summary["longest_function"]
        print(f"Longest function: {lf['name']} ({lf['lines']} lines) at {lf['where']}")
    if summary["deepest_chain"]:
        print(f"Deepest message chain: {summary['deepest_chain']['links']} links at {summary['deepest_chain']['where']}")
    print("\nLargest files (logic lines):")
    for f in summary["largest_files"]:
        print(f"  {f['logic_lines']:6d}  {f['file']}")
    print("\nFindings (severity, smell, location, value):")
    for f in findings:
        print(f"  {f['severity']:4s}  {f['smell']:20s}  {f['where']}  ({f['value']})")
    if args.git and report["git"]:
        print("\nGit churn (commits touching file):")
        for c in report["git"]["churn"]:
            print(f"  {c['commits']:5d}  {c['file']}")
        print("\nCo-change pairs (3+ shared commits, shotgun-surgery hint):")
        for c in report["git"]["co_change"]:
            print(f"  {c['commits']:5d}  {c['files'][0]} <-> {c['files'][1]}")


if __name__ == "__main__":
    main()
