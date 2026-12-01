#!/usr/bin/env python3
"""Complexity census for the design-simplify skill (Phase 1.2 and 1.3).

Scans CSS/SCSS/LESS, HTML, JSX/TSX, Vue, Svelte and Dart sources and counts
unique colors, font sizes, border radii, spacing values and shadows, then
compares each count with the skill's thresholds (colors 8-12, font sizes
6-8, radii 2-3, spacing 6-8 on a 4px scale, shadows 2-4). Flags single-use
colors, font sizes less than 2px apart and off-scale spacing. Per file it
counts interactive elements (> 10 flagged), form fields per <form> (> 7
flagged) and modal/drawer/dialog usages. Python stdlib only; read-only.

Usage:
  complexity_census.py [PATH] [--json] [--top N]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv", "coverage",
        ".dart_tool", "Pods", ".turbo", ".cache", "target"}
EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte",
        ".astro", ".dart"}
COLOR = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|\b(?:rgba?|hsla?|oklch|oklab)\([^)]*\)|"
                   r"\bColor\(0x[0-9A-Fa-f]{8}\)|\b(?:text|bg|border|ring|fill|stroke)-(?:[a-z]+-\d{2,3}|white|black)\b")
DECL = re.compile(r"(?<![\w-])(font-size|fontSize|border-radius|borderRadius|box-shadow|boxShadow|"
                  r"(?:padding|margin)(?:-(?:top|right|bottom|left|inline|block))?|gap|row-gap|column-gap)"
                  r"\s*[:=]\s*['\"]?([^;'\"}\n]+)")
DART_FS = re.compile(r"fontSize:\s*([\d.]+)")
DART_RADIUS = re.compile(r"BorderRadius\.circular\(\s*([\d.]+)")
DART_SPACE = re.compile(r"EdgeInsets\.\w+\(([^)]*)\)|SizedBox\((?:height|width):\s*([\d.]+)")
TW = {"text": re.compile(r"(?<![\w-])text-(xs|sm|base|lg|[2-9]?xl|\[[^\]]+\])\b"),
      "rounded": re.compile(r"(?<![\w-])rounded(?:-(?:none|sm|md|lg|[23]?xl|full|\[[^\]]+\]))?\b"),
      "shadow": re.compile(r"(?<![\w-])shadow(?:-(?:sm|md|lg|xl|2xl|inner|none|\[[^\]]+\]))?\b"),
      "space": re.compile(r"\b(?:p|m|px|py|pt|pb|pl|pr|mx|my|mt|mb|ml|mr|gap|space-[xy])-(\d+(?:\.5)?|\[[^\]]+\])\b")}
INTERACTIVE = re.compile(r"<(button|a|select|input|textarea|Button|Link|IconButton|Switch|Checkbox|Toggle)\b|"
                         r"\b(ElevatedButton|TextButton|OutlinedButton|IconButton|InkWell|GestureDetector|Switch|Checkbox)\(")
FIELD = re.compile(r"<(input|select|textarea|Input|Select|TextField|Textarea)\b(?![^>]*type=[\"'](?:hidden|submit|button)[\"'])|\bTextFormField\(|\bTextField\(")
MODAL = re.compile(r"<(dialog|Modal|Dialog|Drawer|Sheet|Popover|AlertDialog)\b|\bshow(?:Modal)?(?:Bottom)?(?:Sheet|Dialog)\(")
THRESH = {"colors": 12, "font_sizes": 8, "radii": 3, "spacing": 8, "shadows": 4}
PX = re.compile(r"(-?[\d.]+)(px|rem|em)?$")


def to_px(v):
    m = PX.match(v.strip())
    if not m:
        return None
    n = float(m.group(1))
    return n * 16 if m.group(2) in ("rem", "em") else n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=10)
    a = ap.parse_args()
    inv = {k: Counter() for k in ("colors", "font_sizes", "radii", "spacing", "shadows")}
    where = defaultdict(str)
    screens = []
    root = os.path.abspath(a.path)
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if os.path.splitext(f)[1] not in EXTS or ".test." in f or ".spec." in f:
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root)
            try:
                t = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            for c in COLOR.findall(t):
                c = c.lower().replace(" ", "")
                inv["colors"][c] += 1
                where[("colors", c)] = where[("colors", c)] or rel
            for prop, val in DECL.findall(t):
                val = val.strip().rstrip(",").strip()
                if "var(" in val or "theme" in val or val.startswith("$"):
                    continue
                key = ("font_sizes" if "ont" in prop else "radii" if "adius" in prop else
                       "shadows" if "hadow" in prop else "spacing")
                parts = [val] if key in ("shadows", "font_sizes") else val.split()
                for v in parts:
                    if v in ("0", "auto", "inherit", "none", "0px"):
                        continue
                    inv[key][v] += 1
                    where[(key, v)] = where[(key, v)] or rel
            for v in DART_FS.findall(t):
                inv["font_sizes"][v + "px"] += 1
            for v in DART_RADIUS.findall(t):
                inv["radii"][v + "px"] += 1
            for ins, sb in DART_SPACE.findall(t):
                for v in re.findall(r"[\d.]+", ins) + ([sb] if sb else []):
                    if v not in ("0", "0.0"):
                        inv["spacing"][v + "px"] += 1
            for key, rx in TW.items():
                tgt = {"text": "font_sizes", "rounded": "radii", "shadow": "shadows", "space": "spacing"}[key]
                for m in rx.finditer(t):
                    inv[tgt]["tw:" + m.group(0).split("-", 1)[-1] if key == "space" else "tw:" + m.group(0)] += 1
            inter = len(INTERACTIVE.findall(t))
            forms = [len(FIELD.findall(fm)) for fm in re.findall(r"<form\b.*?</form>", t, re.S)] or \
                    ([len(FIELD.findall(t))] if FIELD.search(t) else [])
            modals = len(MODAL.findall(t))
            if inter or forms or modals:
                screens.append({"file": rel, "interactive": inter, "form_fields": forms, "modals": modals})
    report = {}
    for k, c in inv.items():
        r = {"unique": len(c), "threshold": THRESH[k], "over": len(c) > THRESH[k],
             "values": [{"value": v, "uses": n, "first": where.get((k, v), "")} for v, n in c.most_common()]}
        if k == "colors":
            r["single_use"] = [v for v, n in c.items() if n == 1]
        if k == "font_sizes":
            px = sorted({(to_px(v), v) for v in c if to_px(v) is not None})
            r["near_duplicates"] = [[px[i][1], px[i + 1][1]] for i in range(len(px) - 1)
                                    if 0 < px[i + 1][0] - px[i][0] < 2]
        if k == "spacing":
            r["off_scale"] = [v for v in c if to_px(v) is not None and to_px(v) % 4 != 0]
        report[k] = r
    flags = [s for s in screens if s["interactive"] > 10 or any(n > 7 for n in s["form_fields"])]
    out = {"root": root, "inventory": report, "screens": screens, "flagged_screens": flags,
           "modal_total": sum(s["modals"] for s in screens)}
    if a.json:
        print(json.dumps(out, indent=2))
        return
    print(f"{'Category':<12}{'Unique':>7}{'Max':>5}  Status")
    for k, r in report.items():
        print(f"{k:<12}{r['unique']:>7}{r['threshold']:>5}  {'OVER' if r['over'] else 'ok'}")
    for k, r in report.items():
        top = ", ".join(f"{x['value']}x{x['uses']}" for x in r["values"][:a.top])
        print(f"\n{k}: {top}")
        for extra in ("single_use", "near_duplicates", "off_scale"):
            if r.get(extra):
                print(f"  {extra}: {r[extra][:a.top]}")
    print(f"\nModals/drawers/dialogs: {out['modal_total']}")
    print("Flagged screens (>10 interactive or >7 fields in a form):")
    for s in flags:
        print(f"  {s['file']}: {s['interactive']} interactive, form fields {s['form_fields']}, {s['modals']} modals")
    if not flags:
        print("  none")


if __name__ == "__main__":
    sys.exit(main())
