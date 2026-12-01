#!/usr/bin/env python3
"""Harvest and count raw design values for the design-tokens skill.

Scans style-bearing files (CSS/SCSS/Less, HTML, JSX/TSX, Vue, Svelte, Dart,
Swift, Kotlin), extracts colors, spacing, font sizes/weights/line-heights,
radii, shadows, durations, easings, breakpoints and Tailwind classes, then
reports per-value frequency, near-duplicate colors, single-use outliers and
token coverage. Python stdlib only, no network.

Usage:
  harvest_values.py [PATH ...] [--json] [--top N]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts",
        ".vue", ".svelte", ".astro", ".dart", ".swift", ".kt"}
SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "coverage", "vendor", ".dart_tool", "Pods", "target", ".svelte-kit"}

COLOR_RE = re.compile(
    r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
    r"|\b(?:rgba?|hsla?|oklch|oklab|lab|lch|color-mix)\([^)]*\)"
    r"|\bColor\(0x[0-9a-fA-F]{8}\)|\bColors\.\w+(?:\.shade\d+)?|\bColor\.fromARGB\([^)]*\)"
)
DECL_RE = re.compile(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}\n]+)")
PX_RE = re.compile(r"-?\d*\.?\d+(?:px|rem|em|%|vh|vw|ch|dp|sp|s|ms)?\b|clamp\([^)]*\)")
TOKEN_RE = re.compile(r"var\(--|\$[a-z][\w-]*|theme\(|@[a-z][\w-]*|Theme\.of\(|colorScheme\.|textTheme\.|MaterialTheme\.")
MEDIA_RE = re.compile(r"@(?:media|container)[^{]*?\((?:min|max)-width\s*:\s*([\d.]+(?:px|rem|em))")
TW_RE = re.compile(r"\b(?:text|bg|border|ring|fill|stroke|from|to|via)-(?:[a-z]+-\d{2,3}|black|white)(?:/\d+)?\b"
                   r"|\b(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|gap|space-[xy])-(?:\d+(?:\.5)?|\[[^\]]+\])\b"
                   r"|\brounded(?:-[a-z0-9]+)?\b|\bshadow(?:-[a-z0-9]+)?\b|\btext-(?:xs|sm|base|lg|[2-9]?xl)\b")
FLUTTER_SPACE_RE = re.compile(r"\b(?:EdgeInsets\.\w+\(([^)]*)\)|SizedBox\((?:width|height):\s*([\d.]+))")

PROP_CAT = {
    "margin": "spacing", "padding": "spacing", "gap": "spacing", "row-gap": "spacing", "column-gap": "spacing",
    "inset": "spacing", "top": "spacing", "right": "spacing", "bottom": "spacing", "left": "spacing",
    "font-size": "font-size", "font-weight": "font-weight", "line-height": "line-height",
    "letter-spacing": "letter-spacing", "font-family": "font-family", "border-radius": "radius",
    "box-shadow": "shadow", "text-shadow": "shadow", "transition-duration": "duration", "animation-duration": "duration",
    "transition-timing-function": "easing", "animation-timing-function": "easing",
}
EASING_RE = re.compile(r"cubic-bezier\([^)]*\)|\b(?:ease-in-out|ease-in|ease-out|ease|linear|steps\([^)]*\))\b")
DUR_RE = re.compile(r"\b\d*\.?\d+m?s\b")


def prop_cat(prop):
    if prop in PROP_CAT:
        return PROP_CAT[prop]
    for p in ("margin", "padding", "border-radius"):
        if prop.startswith(p + "-") or (p == "border-radius" and prop.endswith("-radius")):
            return "radius" if "radius" in p or prop.endswith("radius") else "spacing"
    if prop in ("transition", "animation"):
        return "motion"
    return None


def hex_rgb(c):
    c = c.lstrip("#")
    if len(c) in (3, 4):
        c = "".join(x * 2 for x in c[:3])
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def files(paths):
    for root in paths:
        if os.path.isfile(root):
            yield root
            continue
        for d, dirs, fs in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.startswith("."))
            for f in sorted(fs):
                if os.path.splitext(f)[1] in EXTS and not f.endswith((".min.css", ".d.ts")):
                    yield os.path.join(d, f)


def harvest(paths):
    counts = defaultdict(Counter)
    where = defaultdict(dict)
    tokenized = raw = 0
    n = 0
    for path in files(paths):
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        n += 1

        def add(cat, val, line):
            val = re.sub(r"\s+", " ", val.strip())
            counts[cat][val] += 1
            where[cat].setdefault(val, f"{path}:{line}")

        for i, line in enumerate(text.splitlines(), 1):
            for m in COLOR_RE.finditer(line):
                add("color", m.group(0).lower() if m.group(0).startswith("#") else m.group(0), i)
            for m in DECL_RE.finditer(line):
                prop, value = m.group(1).lower(), m.group(2).strip().rstrip(",")
                if prop.startswith("--"):
                    continue  # token definition, not a usage
                cat = prop_cat(prop)
                if cat is None and not COLOR_RE.search(value):
                    continue
                if TOKEN_RE.search(value):
                    tokenized += 1
                    continue
                raw += 1
                if cat in ("spacing", "radius"):
                    for v in PX_RE.findall(value):
                        if v not in ("0", "auto"):
                            add(cat, v, i)
                elif cat in ("font-size", "font-weight", "line-height", "letter-spacing", "font-family", "shadow", "easing", "duration"):
                    add(cat, value, i)
                elif cat == "motion":
                    for v in DUR_RE.findall(value):
                        add("duration", v, i)
                    for v in EASING_RE.findall(value):
                        add("easing", v, i)
            for m in MEDIA_RE.finditer(line):
                add("breakpoint", m.group(1), i)
            for m in (TW_RE.finditer(line) if not path.endswith((".css", ".scss", ".sass", ".less")) else ()):
                add("tailwind-class", m.group(0), i)
            for m in FLUTTER_SPACE_RE.finditer(line):
                for v in re.findall(r"[\d.]+", m.group(1) or m.group(2) or ""):
                    add("spacing", v + "dp", i)
    return n, counts, where, tokenized, raw


def near_dupes(colors, threshold):
    hexes = [(c, hex_rgb(c)) for c in colors if c.startswith("#")]
    hexes = [(c, rgb) for c, rgb in hexes if rgb]
    out = []
    for i, (a, ra) in enumerate(hexes):
        for b, rb in hexes[i + 1:]:
            d = sum((x - y) ** 2 for x, y in zip(ra, rb)) ** 0.5
            if 0 < d <= threshold:
                out.append({"a": a, "b": b, "distance": round(d, 1), "count_a": colors[a], "count_b": colors[b]})
    return sorted(out, key=lambda x: x["distance"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=25, help="values to show per category")
    ap.add_argument("--near", type=float, default=12.0, help="RGB distance for near-duplicate colors")
    args = ap.parse_args()
    n, counts, where, tok, raw = harvest(args.paths)
    coverage = round(100 * tok / (tok + raw), 1) if tok + raw else 0.0
    dupes = near_dupes(counts.get("color", Counter()), args.near)
    report = {
        "files_scanned": n,
        "token_coverage_pct": coverage, "tokenized_declarations": tok, "raw_declarations": raw,
        "categories": {cat: [{"value": v, "count": c, "first_seen": where[cat][v]} for v, c in cnt.most_common()]
                       for cat, cnt in sorted(counts.items())},
        "near_duplicate_colors": dupes,
        "single_use_outliers": {cat: [v for v, c in cnt.items() if c == 1] for cat, cnt in counts.items() if cat != "tailwind-class"},
    }
    if args.json:
        json.dump(report, sys.stdout, indent=2)
        print()
        return
    print(f"Files scanned: {n}")
    print(f"Token coverage: {coverage}% ({tok} declarations use tokens, {raw} use raw values)")
    for cat, items in report["categories"].items():
        print(f"\n## {cat}: {len(items)} unique, {sum(x['count'] for x in items)} uses")
        for x in items[: args.top]:
            print(f"  {x['count']:5d}  {x['value']}   ({x['first_seen']})")
        if len(items) > args.top:
            print(f"  ... {len(items) - args.top} more (use --json for all)")
    if dupes:
        print("\n## Near-duplicate colors (merge candidates)")
        for d in dupes[: args.top]:
            print(f"  {d['a']} ({d['count_a']}x) ~ {d['b']} ({d['count_b']}x)  distance {d['distance']}")
    print("\n## Single-use values per category (outlier candidates)")
    for cat, vals in report["single_use_outliers"].items():
        if vals:
            print(f"  {cat}: {len(vals)}  e.g. " + ", ".join(vals[:8]))


if __name__ == "__main__":
    main()
