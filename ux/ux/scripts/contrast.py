#!/usr/bin/env python3
"""WCAG 2.x contrast checker for the ux skill.

Computes exact contrast ratios instead of eyeballing them, and grades each
pair for normal text (4.5:1), large text and non-text UI (3:1), and AAA.
Accepts #rgb, #rrggbb, #rrggbbaa, rgb()/rgba(), Flutter 0xAARRGGBB and
Color(0xAARRGGBB). Translucent foregrounds are composited over the
background. Python stdlib only, no network.

Usage:
  contrast.py FG BG [FG BG ...]          pairs on the command line
  contrast.py --file pairs.txt           one "fg bg [label]" per line (# comments ok)
  contrast.py --matrix FG1,FG2 BG1,BG2   every foreground against every background
  add --large to grade as large text (18pt+ or 14pt+ bold), --json for JSON
"""
import argparse
import json
import re
import sys


def parse(c):
    s = c.strip()
    m = re.fullmatch(r"(?:Color\()?0x([0-9a-fA-F]{8})\)?", s)
    if m:
        v = m.group(1)
        return tuple(int(v[i:i + 2], 16) for i in (2, 4, 6)) + (int(v[0:2], 16) / 255,)
    m = re.fullmatch(r"#?([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", s)
    if m:
        v = m.group(1)
        if len(v) in (3, 4):
            v = "".join(ch * 2 for ch in v)
        a = int(v[6:8], 16) / 255 if len(v) == 8 else 1.0
        return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
    m = re.fullmatch(r"rgba?\(\s*([\d.]+%?)[\s,]+([\d.]+%?)[\s,]+([\d.]+%?)(?:[\s,/]+([\d.]+%?))?\s*\)", s, re.I)
    if m:
        def ch(x):
            return round(float(x[:-1]) * 2.55) if x.endswith("%") else int(float(x))
        a = m.group(4)
        alpha = 1.0 if a is None else (float(a[:-1]) / 100 if a.endswith("%") else float(a))
        return (ch(m.group(1)), ch(m.group(2)), ch(m.group(3)), alpha)
    raise ValueError(f"unsupported color: {c!r}")


def composite(fg, bg):
    a = fg[3]
    return tuple(round(fg[i] * a + bg[i] * (1 - a)) for i in range(3))


def luminance(rgb):
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg_s, bg_s):
    fg, bg = parse(fg_s), parse(bg_s)
    if bg[3] < 1:
        bg = composite(bg, (255, 255, 255, 1)) + (1.0,)  # assume white page under a translucent background
    f = composite(fg, bg)
    l1, l2 = sorted((luminance(f), luminance(bg[:3])), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def grade(r, large):
    need_aa = 3.0 if large else 4.5
    need_aaa = 4.5 if large else 7.0
    return {
        "text_AA": r >= need_aa, "text_AAA": r >= need_aaa, "non_text_3to1": r >= 3.0,
        "required_AA": need_aa,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("colors", nargs="*")
    ap.add_argument("--file")
    ap.add_argument("--matrix", nargs=2, metavar=("FGS", "BGS"))
    ap.add_argument("--large", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    pairs = []
    if args.colors:
        if len(args.colors) % 2:
            ap.error("colors must come in FG BG pairs")
        pairs += [(args.colors[i], args.colors[i + 1], "") for i in range(0, len(args.colors), 2)]
    if args.file:
        for line in open(args.file, encoding="utf-8"):
            line = re.sub(r"(^|\s)#(\s.*|$)", "", line)  # "# comment" lines and trailing " # notes"
            parts = re.findall(r"rgba?\([^)]*\)|\S+", line)
            if len(parts) >= 2:
                pairs.append((parts[0], parts[1], " ".join(parts[2:])))
    if args.matrix:
        for fg in args.matrix[0].split(","):
            for bg in args.matrix[1].split(","):
                pairs.append((fg, bg, ""))
    if not pairs:
        ap.error("no color pairs given")

    rows, failed = [], 0
    for fg, bg, label in pairs:
        try:
            r = ratio(fg, bg)
        except ValueError as exc:
            rows.append({"fg": fg, "bg": bg, "label": label, "error": str(exc)})
            failed += 1
            continue
        g = grade(r, args.large)
        failed += not g["text_AA"]
        rows.append({"fg": fg, "bg": bg, "label": label, "ratio": round(r, 2), **g})

    if args.json:
        json.dump(rows, sys.stdout, indent=2)
        print()
    else:
        kind = "large text" if args.large else "normal text"
        print(f"| FG | BG | Label | Ratio | AA {kind} | AAA | Non-text 3:1 |")
        print("|---|---|---|---|---|---|---|")
        for x in rows:
            if "error" in x:
                print(f"| {x['fg']} | {x['bg']} | {x['label']} | ERROR: {x['error']} | | | |")
                continue
            yn = lambda b: "pass" if b else "FAIL"
            print(f"| {x['fg']} | {x['bg']} | {x['label']} | {x['ratio']:.2f}:1 | {yn(x['text_AA'])} (needs {x['required_AA']}:1) | {yn(x['text_AAA'])} | {yn(x['non_text_3to1'])} |")
        print(f"\n{len(rows) - failed}/{len(rows)} pairs pass AA for {kind}.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
