#!/usr/bin/env python3
"""Hardcoded-string scan and locale-file validator for the i18n skill.

scan PATH
    Lists likely user-facing hardcoded strings with file:line and context:
    JSX/HTML text nodes, user-visible attributes (placeholder, title, alt,
    aria-label, label), Flutter Text()/hintText/labelText/tooltip literals,
    and toast/alert/snackbar/throw-to-UI messages. Skips tests, logs, URLs,
    paths, identifiers and strings already wrapped in t()/intl calls.
check BASE [TARGET ...] [--src DIR]
    Compares flat or nested JSON / ARB locale files against the base: keys
    missing in each target, extra keys, interpolation placeholders that differ
    ({name}, {{name}}, %s), unbalanced ICU braces, and remaining [TRANSLATE]
    entries per locale. With --src it also lists base keys not referenced
    anywhere in the source tree (orphans). Exits 1 on any missing key,
    placeholder mismatch or ICU error.

Reads files only. Python stdlib only.

Usage:
  i18n_check.py scan [PATH] [--json]
  i18n_check.py check BASE.json [TARGET.json ...] [--src DIR] [--json]
"""
import argparse, json, os, re, sys

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv", "__pycache__",
        "coverage", "target", ".dart_tool", "Pods", ".cache", "l10n", "locales", "i18n", "generated"}
EXTS = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".dart", ".ts", ".js"}
TESTISH = re.compile(r"(\.test\.|\.spec\.|_test\.dart$|/tests?/|/__tests__/|stories)")
JSX_TEXT = re.compile(r">\s*([A-Za-z][^<>{}\n]*[A-Za-z.!?:])\s*<")
ATTR = re.compile(r"\b(placeholder|title|alt|aria-label|label|hintText|labelText|tooltip|semanticsLabel|helperText|errorText)\s*[:=]\s*[\"']([^\"'{}$]{2,})[\"']")
DART_TEXT = re.compile(r"\bText\(\s*['\"]([^'\"$]{2,})['\"]")
MSG = re.compile(r"\b(toast(?:\.\w+)?|alert|showSnackBar|SnackBar|message|notify|setError)\s*\(\s*(?:content:\s*Text\()?\s*['\"`]([^'\"`$]{3,})['\"`]")
NOT_UI = re.compile(r"^(https?:|/|\.|#|[\w-]+\.(png|svg|jpg|json|js|css)$|[a-z]+[A-Z_]\w*$|[A-Z0-9_]+$|[\w-]+$)")


def scan(root):
    out = []
    for dp, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in SKIP and not d.startswith(".")]
        for f in fs:
            if os.path.splitext(f)[1] not in EXTS:
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root)
            if TESTISH.search("/" + rel.replace(os.sep, "/")):
                continue
            jsxish = f.endswith((".tsx", ".jsx", ".vue", ".svelte", ".html"))
            for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
                s = line.strip()
                if s.startswith(("//", "*", "/*", "import ", "console.", "print(", "debugPrint", "logger", "log.")):
                    continue
                hits = []
                if jsxish:
                    hits += [("text", m) for m in JSX_TEXT.findall(line)]
                hits += [(a, v) for a, v in ATTR.findall(line)]
                if f.endswith(".dart"):
                    hits += [("Text", m) for m in DART_TEXT.findall(line)]
                hits += [(k.split(".")[0], v) for k, v in MSG.findall(line)]
                for ctx, val in hits:
                    val = val.strip()
                    if " " not in val and NOT_UI.match(val):
                        continue
                    if re.search(r"\b(t|i18n\.t|\$t|intl\.formatMessage|AppLocalizations)\(", line) and val in line.split("(", 1)[-1][:3]:
                        continue
                    out.append({"file": rel, "line": i, "context": ctx, "text": val})
    return out


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        if k.startswith("@"):  # ARB metadata
            continue
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, key))
        else:
            out[key] = str(v)
    return out


PH = re.compile(r"\{\{\s*(\w+)\s*\}\}|\{\s*(\w+)\s*(?:,|\})|%(?:\d+\$)?[sd@]")


def placeholders(s):
    return sorted({(a or b or m.group(0)) for m in PH.finditer(s) for a, b in [m.groups()]})


def icu_ok(s):
    depth = 0
    for ch in s:
        depth += ch == "{"
        depth -= ch == "}"
        if depth < 0:
            return False
    return depth == 0


def check(base, targets, src):
    b = flatten(json.load(open(base, encoding="utf-8")))
    res = {"base": base, "base_keys": len(b), "icu_errors": [], "locales": {}}
    res["icu_errors"] = [k for k, v in b.items() if not icu_ok(v)]
    bad = bool(res["icu_errors"])
    for t in targets:
        d = flatten(json.load(open(t, encoding="utf-8")))
        missing = sorted(set(b) - set(d))
        extra = sorted(set(d) - set(b))
        mism = [k for k in b if k in d and placeholders(b[k]) != placeholders(d[k])]
        icu = [k for k, v in d.items() if not icu_ok(v)]
        todo = sum(1 for v in d.values() if v.startswith("[TRANSLATE]"))
        res["locales"][t] = {"keys": len(d), "missing": missing, "extra": extra, "placeholder_mismatch": mism,
                             "icu_errors": icu, "translate_pending": todo}
        bad = bad or bool(missing or mism or icu)
    if src:
        blob = []
        for dp, ds, fs in os.walk(src):
            ds[:] = [x for x in ds if x not in SKIP and not x.startswith(".")]
            for f in fs:
                if os.path.splitext(f)[1] in EXTS:
                    blob.append(open(os.path.join(dp, f), encoding="utf-8", errors="replace").read())
        text = "\n".join(blob)
        res["orphans"] = [k for k in b if k not in text and k.split(".")[-1] not in text]
    return res, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("path", nargs="?", default="."); s.add_argument("--json", action="store_true")
    c = sub.add_parser("check"); c.add_argument("base"); c.add_argument("targets", nargs="*")
    c.add_argument("--src"); c.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.cmd == "scan":
        r = scan(os.path.abspath(a.path))
        if a.json:
            print(json.dumps(r, indent=2))
        else:
            for h in r:
                print(f"{h['file']}:{h['line']}  [{h['context']}]  {h['text']}")
            print(f"\n{len(r)} candidate strings in {len({h['file'] for h in r})} files")
        return 0
    r, bad = check(a.base, a.targets, a.src)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"base {r['base']}: {r['base_keys']} keys; ICU errors: {r['icu_errors'] or 'none'}")
        for t, v in r["locales"].items():
            print(f"{t}: {v['keys']} keys, missing {len(v['missing'])}, extra {len(v['extra'])}, "
                  f"placeholder mismatch {len(v['placeholder_mismatch'])}, ICU errors {len(v['icu_errors'])}, "
                  f"[TRANSLATE] pending {v['translate_pending']}")
            for k in ("missing", "extra", "placeholder_mismatch", "icu_errors"):
                if v[k]:
                    print(f"  {k}: {', '.join(v[k][:15])}")
        if "orphans" in r:
            print(f"orphan keys (not referenced in source): {', '.join(r['orphans']) or 'none'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
