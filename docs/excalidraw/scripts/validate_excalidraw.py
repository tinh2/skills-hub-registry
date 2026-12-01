#!/usr/bin/env python3
"""Validator for the excalidraw skill's self-healing step.

Checks each .excalidraw file against the skill's rules: valid JSON,
type "excalidraw", version 2, non-empty elements; every element carries the
required base fields (plus text and arrow extras); fontFamily is 1, 2 or 3;
ids are unique; arrow start/end bindings and text containerIds resolve;
bound shapes list the arrow in boundElements; no two non-arrow shapes overlap
by more than 50% of the smaller box
(a dashed boundary box at least 4x larger may enclose shapes); coordinates stay within -2000..4000.
Prints element counts per file for the output table and exits 1 on any
error. Python stdlib only.

Usage:
  validate_excalidraw.py FILE_OR_DIR [...] [--json]
"""
import argparse
import json
import os
import sys

BASE = ["id", "type", "x", "y", "width", "height", "angle", "strokeColor", "backgroundColor", "fillStyle",
        "strokeWidth", "strokeStyle", "roughness", "opacity", "groupIds", "frameId", "roundness", "seed",
        "version", "versionNonce", "isDeleted", "boundElements", "updated", "link", "locked"]
TEXT = ["text", "fontSize", "fontFamily", "textAlign", "verticalAlign", "containerId", "originalText", "lineHeight"]
ARROW = ["points", "startBinding", "endBinding", "endArrowhead"]
LINEAR = {"arrow", "line"}


def overlap(a, b):
    ax2, ay2 = a["x"] + abs(a["width"]), a["y"] + abs(a["height"])
    bx2, by2 = b["x"] + abs(b["width"]), b["y"] + abs(b["height"])
    w = min(ax2, bx2) - max(a["x"], b["x"])
    h = min(ay2, by2) - max(a["y"], b["y"])
    if w <= 0 or h <= 0:
        return 0.0
    smaller = min(abs(a["width"] * a["height"]), abs(b["width"] * b["height"])) or 1
    return w * h / smaller


def validate(path):
    errs, warns = [], []
    try:
        doc = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return {"file": path, "elements": 0, "errors": [f"invalid JSON: {e}"], "warnings": []}
    if doc.get("type") != "excalidraw":
        errs.append('top-level type must be "excalidraw"')
    if doc.get("version") != 2:
        errs.append("top-level version must be 2")
    els = [e for e in doc.get("elements") or [] if not e.get("isDeleted")]
    if not els:
        errs.append("elements must be a non-empty array")
    ids = {}
    for e in els:
        eid = e.get("id", "?")
        if eid in ids:
            errs.append(f"duplicate id {eid}")
        ids[eid] = e
        need = BASE + (TEXT if e.get("type") == "text" else []) + (ARROW if e.get("type") in LINEAR else [])
        miss = [f for f in need if f not in e]
        if miss:
            errs.append(f"{eid} ({e.get('type')}): missing {', '.join(miss)}")
        if e.get("type") == "text" and e.get("fontFamily") not in (1, 2, 3):
            errs.append(f"{eid}: fontFamily {e.get('fontFamily')!r} not in 1/2/3")
        for k in ("x", "y"):
            v = e.get(k)
            if isinstance(v, (int, float)) and not -2000 <= v <= 4000:
                errs.append(f"{eid}: {k}={v} outside -2000..4000")
    for e in els:
        eid = e.get("id")
        if e.get("type") in LINEAR:
            pts = e.get("points") or []
            if pts and pts[0] != [0, 0]:
                warns.append(f"{eid}: first point should be [0,0]")
            for side in ("startBinding", "endBinding"):
                b = e.get(side)
                if b:
                    tgt = ids.get(b.get("elementId"))
                    if not tgt:
                        errs.append(f"{eid}: {side} -> missing element {b.get('elementId')}")
                    elif not any(x.get("id") == eid for x in tgt.get("boundElements") or []):
                        warns.append(f"{eid}: {tgt['id']} does not list this arrow in boundElements")
                elif e.get("type") == "arrow":
                    warns.append(f"{eid}: unbound {side}")
        if e.get("type") == "text" and e.get("containerId") and e["containerId"] not in ids:
            errs.append(f"{eid}: containerId -> missing element {e['containerId']}")
    shapes = [e for e in els if e.get("type") not in LINEAR | {"text"}
              and all(isinstance(e.get(k), (int, float)) for k in ("x", "y", "width", "height"))]
    for i, a in enumerate(shapes):
        for b in shapes[i + 1:]:
            if set(a.get("groupIds") or []) & set(b.get("groupIds") or []):
                continue
            big = max((a, b), key=lambda s: abs(s["width"] * s["height"]))
            small = b if big is a else a
            if big.get("strokeStyle") == "dashed" and \
                    abs(big["width"] * big["height"]) >= 4 * abs(small["width"] * small["height"]):
                continue  # system-boundary box enclosing a container is intended
            r = overlap(a, b)
            if r > 0.5:
                errs.append(f"{a['id']} and {b['id']} overlap {r:.0%}")
    counts = {}
    for e in els:
        counts[e.get("type")] = counts.get(e.get("type"), 0) + 1
    return {"file": path, "elements": len(els), "by_type": counts, "errors": errs, "warnings": warns}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    files = []
    for p in a.paths:
        if os.path.isdir(p):
            for dp, _, fn in os.walk(p):
                files += [os.path.join(dp, f) for f in sorted(fn) if f.endswith(".excalidraw")]
        else:
            files.append(p)
    res = [validate(f) for f in files]
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        print("| File | Elements | Status |\n|---|---|---|")
        for r in res:
            print(f"| {r['file']} | {r['elements']} | {'FAIL' if r['errors'] else 'ok'} |")
        for r in res:
            for e in r["errors"]:
                print(f"ERROR {r['file']}: {e}")
            for w in r["warnings"]:
                print(f"warn  {r['file']}: {w}")
    return 1 if any(r["errors"] for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())
