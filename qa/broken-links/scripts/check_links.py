#!/usr/bin/env python3
"""Local link, anchor and import checker for the broken-links skill.

Extracts links from Markdown, HTML and JS/TS sources and resolves them on
disk: relative file links, same- and cross-file #anchors (GitHub heading
slugs plus HTML id/name attributes), image/asset paths, and relative or
tsconfig-aliased imports (with index files and extension probing). Broken
targets get a closest-match suggestion. External URLs are listed as
UNCHECKED; this script never fetches anything. Python stdlib only.

Usage:
  check_links.py [PATH ...] [--json] [--include-external] [--no-imports]
"""
import argparse
import difflib
import json
import os
import re
import sys
import unicodedata
from urllib.parse import unquote

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv", "__pycache__",
        "coverage", "target", ".dart_tool", "Pods", ".turbo", ".cache"}
DOC_EXTS = {".md", ".mdx", ".markdown"}
HTML_EXTS = {".html", ".htm", ".vue", ".svelte", ".astro", ".jsx", ".tsx"}
CODE_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro"}
RESOLVE_EXTS = ["", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".vue", ".svelte", ".d.ts",
                "/index.ts", "/index.tsx", "/index.js", "/index.jsx", "/index.mjs"]

MD_LINK = re.compile(r"!?\[(?:[^\]\[]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^\"']*[\"'])?\s*\)")
MD_REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+[\"'(].*)?$", re.M)
AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
HTML_ATTR = re.compile(r"\b(?:href|src|action|poster)\s*=\s*[\"']([^\"'{}$]+)[\"']", re.I)
SRCSET = re.compile(r"\bsrcset\s*=\s*[\"']([^\"']+)[\"']", re.I)
IMPORT = re.compile(r"""(?:\bfrom\s+|\bimport\s*\(\s*|\brequire\s*\(\s*|^\s*import\s+)["']([^"']+)["']""", re.M)
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$", re.M)
ID_ATTR = re.compile(r"\b(?:id|name)\s*=\s*[\"']([^\"']+)[\"']")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def slug(text):
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_~]", "", text).strip().lower()
    text = "".join(ch for ch in unicodedata.normalize("NFKC", text) if ch.isalnum() or ch in " -_")
    return text.replace(" ", "-")


_anchor_cache = {}


def anchors(path):
    if path in _anchor_cache:
        return _anchor_cache[path]
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return set()
    out, seen = set(), {}
    body = FENCE.sub("", text) if os.path.splitext(path)[1] in DOC_EXTS else text
    for _, title in HEADING.findall(body):
        s = slug(title)
        n = seen.get(s, 0)
        out.add(s if n == 0 else f"{s}-{n}")
        seen[s] = n + 1
    out |= set(ID_ATTR.findall(text))
    _anchor_cache[path] = out
    return out


def load_aliases(root):
    aliases = {}
    for name in ("tsconfig.json", "jsconfig.json"):
        p = os.path.join(root, name)
        if not os.path.exists(p):
            continue
        raw = open(p, encoding="utf-8", errors="replace").read()
        raw = re.sub(r"(?<![:\"'])//.*$", "", raw, flags=re.M)
        raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
        raw = re.sub(r",(\s*[}\]])", r"\1", raw)
        try:
            opts = json.loads(raw).get("compilerOptions", {})
        except json.JSONDecodeError:
            continue
        base = os.path.join(root, opts.get("baseUrl", "."))
        for k, v in (opts.get("paths") or {}).items():
            if v:
                aliases[k.rstrip("*")] = os.path.join(base, v[0].rstrip("*"))
    return aliases


def walk(paths):
    for root in paths:
        if os.path.isfile(root):
            yield root
            continue
        for d, dirs, files in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.startswith("."))
            for f in sorted(files):
                yield os.path.join(d, f)


def suggest(target_path):
    d, name = os.path.split(target_path)
    if not os.path.isdir(d or "."):
        return None
    m = difflib.get_close_matches(name, os.listdir(d or "."), n=1, cutoff=0.6)
    return os.path.join(d, m[0]) if m else None


def check_file_link(src, target, root, results, line, kind):
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("//"):
        if target.startswith(("http://", "https://", "//")):
            results.append({"file": src, "line": line, "kind": "url", "target": target, "status": "UNCHECKED"})
        return
    path_part, _, frag = target.partition("#")
    path_part = unquote(path_part.split("?")[0])
    if not path_part:
        dest = src
    elif path_part.startswith("/"):
        dest = next((c for c in (os.path.join(root, path_part.lstrip("/")), os.path.join(root, "public", path_part.lstrip("/")))
                     if os.path.exists(c)), os.path.join(root, path_part.lstrip("/")))
    else:
        dest = os.path.normpath(os.path.join(os.path.dirname(src), path_part))
    if path_part and not os.path.exists(dest):
        if os.path.isdir(dest.rstrip("/")) or os.path.exists(dest + ".md"):
            pass
        else:
            s = suggest(dest)
            results.append({"file": src, "line": line, "kind": kind, "target": target, "status": "FILE_MISSING",
                            "suggestion": os.path.relpath(s, os.path.dirname(src)) if s else None})
            return
    if frag and (os.path.splitext(dest)[1] in DOC_EXTS | HTML_EXTS) and os.path.isfile(dest):
        found = anchors(dest)
        if frag not in found and frag.lower() not in found and not re.fullmatch(r"L\d+(-L\d+)?", frag):
            m = difflib.get_close_matches(frag.lower(), list(found), n=1, cutoff=0.5)
            results.append({"file": src, "line": line, "kind": "anchor", "target": target, "status": "ANCHOR_MISSING",
                            "suggestion": ("#" + m[0]) if m else None})
            return
    results.append({"file": src, "line": line, "kind": kind, "target": target, "status": "EXISTS"})


def check_import(src, spec, root, aliases, results, line):
    base = None
    if spec.startswith("."):
        base = os.path.normpath(os.path.join(os.path.dirname(src), spec))
    else:
        for prefix, target in sorted(aliases.items(), key=lambda x: -len(x[0])):
            if prefix and spec.startswith(prefix):
                base = os.path.normpath(os.path.join(target, spec[len(prefix):]))
                break
    if base is None:
        return  # bare package import: resolved by the package manager, not checked here
    stem = re.sub(r"\.(js|mjs|cjs|jsx)$", "", base)
    for cand in [base + e for e in RESOLVE_EXTS] + [stem + e for e in RESOLVE_EXTS]:
        if os.path.isfile(cand):
            results.append({"file": src, "line": line, "kind": "import", "target": spec, "status": "EXISTS"})
            return
    s = suggest(base)
    results.append({"file": src, "line": line, "kind": "import", "target": spec, "status": "BROKEN",
                    "suggestion": os.path.relpath(s, os.path.dirname(src)) if s else None})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--include-external", action="store_true", help="list UNCHECKED external URLs in text output")
    ap.add_argument("--no-imports", action="store_true", help="skip JS/TS import resolution")
    args = ap.parse_args()
    root = args.paths[0] if os.path.isdir(args.paths[0]) else os.path.dirname(args.paths[0]) or "."
    aliases = load_aliases(root)
    results, scanned = [], 0
    for path in walk(args.paths):
        ext = os.path.splitext(path)[1]
        if ext not in DOC_EXTS | HTML_EXTS | CODE_EXTS:
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        scanned += 1
        lineno = lambda pos: text.count("\n", 0, pos) + 1
        if ext in DOC_EXTS:
            masked = FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
            masked = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), masked)
            for rx in (MD_LINK, MD_REF_DEF, AUTOLINK):
                for m in rx.finditer(masked):
                    check_file_link(path, m.group(1), root, results, lineno(m.start()), "link")
        if ext in DOC_EXTS | HTML_EXTS:
            for m in HTML_ATTR.finditer(text):
                check_file_link(path, m.group(1).strip(), root, results, lineno(m.start()), "asset")
            for m in SRCSET.finditer(text):
                for part in m.group(1).split(","):
                    if part.strip():
                        check_file_link(path, part.split()[0], root, results, lineno(m.start()), "asset")
        if ext in CODE_EXTS and not args.no_imports:
            for m in IMPORT.finditer(text):
                check_import(path, m.group(1), root, aliases, results, lineno(m.start()))

    broken = [r for r in results if r["status"] in ("FILE_MISSING", "ANCHOR_MISSING", "BROKEN")]
    external = [r for r in results if r["status"] == "UNCHECKED"]
    stats = {"files_scanned": scanned, "links_checked": len(results), "ok": sum(r["status"] == "EXISTS" for r in results),
             "broken": len(broken), "external_unchecked": len(external)}
    if args.json:
        json.dump({"stats": stats, "broken": broken, "external": external}, sys.stdout, indent=2)
        print()
    else:
        print(f"Files scanned: {stats['files_scanned']} | references: {stats['links_checked']} | ok: {stats['ok']} | "
              f"broken: {stats['broken']} | external unchecked: {stats['external_unchecked']}")
        for r in broken:
            hint = f"  -> did you mean {r['suggestion']}?" if r.get("suggestion") else ""
            print(f"  {r['status']:14s} {r['file']}:{r['line']}  [{r['kind']}] {r['target']}{hint}")
        if args.include_external:
            for r in external:
                print(f"  UNCHECKED      {r['file']}:{r['line']}  {r['target']}")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
