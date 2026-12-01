#!/usr/bin/env python3
"""Fastlane metadata auditor for the app-store-optimization skill.

Walks fastlane/metadata (iOS: <locale>/name.txt, subtitle.txt, keywords.txt,
description.txt, promotional_text.txt; Android: android/<locale>/title.txt,
short_description.txt, full_description.txt) and reports, per locale:
character usage vs. store limits with under-use flags, keyword-field words
duplicated in the title/subtitle, spaces after commas, keyword density of the
words you pass with --keyword, screenshot counts and pixel sizes (PNG/JPEG
headers), and which elements each locale is missing compared with the
primary locale. Offline, Python stdlib only.

Usage:
  aso_audit.py [METADATA_DIR] [--keyword WORD ...] [--primary en-US] [--json]
"""
import argparse
import json
import os
import re
import struct
import sys

IOS = {"name.txt": 30, "subtitle.txt": 30, "keywords.txt": 100, "promotional_text.txt": 170,
       "description.txt": 4000, "release_notes.txt": 4000}
ANDROID = {"title.txt": 30, "short_description.txt": 80, "full_description.txt": 4000}
UNDERUSE = {"subtitle.txt": 25, "keywords.txt": 90, "short_description.txt": 60}
SHOT_LIMIT = {"ios": 10, "android": 8}
IMG = (".png", ".jpg", ".jpeg")


def read(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def img_size(p):
    try:
        with open(p, "rb") as f:
            head = f.read(26)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    m = f.read(4)
                    if len(m) < 4 or m[0] != 0xFF:
                        return None
                    seg, ln = m[1], struct.unpack(">H", m[2:4])[0]
                    if 0xC0 <= seg <= 0xCF and seg not in (0xC4, 0xC8, 0xCC):
                        d = f.read(5)
                        h, w = struct.unpack(">HH", d[1:5])
                        return (w, h)
                    f.seek(ln - 2, 1)
    except OSError:
        pass
    return None


def words(s):
    return [w for w in re.findall(r"[\w']+", (s or "").lower())]


def screenshots(d):
    out = []
    for root, _, files in os.walk(d):
        for fn in sorted(files):
            if fn.lower().endswith(IMG):
                p = os.path.join(root, fn)
                out.append({"file": os.path.relpath(p, d), "size": img_size(p)})
    return out


def audit_locale(path, platform, limits, keywords):
    r = {"fields": {}, "flags": []}
    for fn, lim in limits.items():
        t = read(os.path.join(path, fn))
        if t is None:
            continue
        n = len(t)
        r["fields"][fn] = {"chars": n, "limit": lim}
        if n > lim:
            r["flags"].append(f"{fn}: {n}/{lim} OVER LIMIT")
        elif fn in UNDERUSE and n < UNDERUSE[fn]:
            r["flags"].append(f"{fn}: {n}/{lim} under-used (aim for {UNDERUSE[fn]}+)")
    if platform == "ios":
        kw = read(os.path.join(path, "keywords.txt"))
        if kw:
            if re.search(r",\s", kw):
                r["flags"].append("keywords.txt: spaces after commas waste characters")
            terms = [k.strip().lower() for k in kw.split(",") if k.strip()]
            seen = set(words(read(os.path.join(path, "name.txt"))) + words(read(os.path.join(path, "subtitle.txt"))))
            dup = sorted({w for k in terms for w in words(k) if w in seen})
            if dup:
                r["flags"].append("keywords.txt repeats title/subtitle words: " + ", ".join(dup))
            rep = sorted({t for t in terms if terms.count(t) > 1})
            if rep:
                r["flags"].append("keywords.txt duplicate terms: " + ", ".join(rep))
            r["keywords"] = terms
    desc = read(os.path.join(path, "full_description.txt" if platform == "android" else "description.txt"))
    if desc and keywords:
        ws = words(desc)
        dens = {}
        for k in keywords:
            kl = k.lower()
            c = len(re.findall(r"(?<![\w])" + re.escape(kl) + r"(?![\w])", desc.lower()))
            dens[k] = c
            if platform == "android" and c < 3:
                r["flags"].append(f"description: '{k}' appears {c}x (target 3-5)")
            elif c > 8:
                r["flags"].append(f"description: '{k}' appears {c}x (possible stuffing)")
        r["density"] = dens
        r["description_words"] = len(ws)
    sdir = os.path.join(path, "images") if platform == "android" else path
    shots = screenshots(sdir) if os.path.isdir(sdir) else []
    if platform == "ios":
        sp = os.path.join(os.path.dirname(os.path.dirname(path)), "screenshots", os.path.basename(path))
        if os.path.isdir(sp):
            shots = screenshots(sp)
    r["screenshots"] = len(shots)
    r["screenshot_sizes"] = sorted({f"{s['size'][0]}x{s['size'][1]}" for s in shots if s["size"]})
    if platform == "android":
        fg = [s for s in shots if "featuregraphic" in s["file"].lower().replace("_", "")]
        if not fg:
            r["flags"].append("no feature graphic (1024x500)")
        elif fg[0]["size"] and tuple(fg[0]["size"]) != (1024, 500):
            r["flags"].append(f"feature graphic is {fg[0]['size'][0]}x{fg[0]['size'][1]}, need 1024x500")
        phone = [s for s in shots if "phone" in s["file"].lower()]
        if len(phone) > SHOT_LIMIT["android"]:
            r["flags"].append(f"{len(phone)} phone screenshots (Play allows {SHOT_LIMIT['android']})")
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir", nargs="?", default="fastlane/metadata")
    ap.add_argument("--keyword", action="append", default=[])
    ap.add_argument("--primary", default="en-US")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.dir):
        sys.exit(f"no metadata dir: {a.dir}")
    report = {"ios": {}, "android": {}}
    for platform, base, limits in (("ios", a.dir, IOS), ("android", os.path.join(a.dir, "android"), ANDROID)):
        if not os.path.isdir(base):
            continue
        for loc in sorted(os.listdir(base)):
            p = os.path.join(base, loc)
            if not os.path.isdir(p) or loc in ("android", "review_information", "trade_representative_contact_information"):
                continue
            if not any(os.path.exists(os.path.join(p, f)) for f in limits):
                continue
            report[platform][loc] = audit_locale(p, platform, limits, a.keyword)
        locs = report[platform]
        prim = locs.get(a.primary) or (next(iter(locs.values())) if locs else None)
        if prim:
            for loc, r in locs.items():
                miss = sorted(set(prim["fields"]) - set(r["fields"]))
                if miss:
                    r["flags"].append("missing vs primary: " + ", ".join(miss))
    if a.json:
        print(json.dumps(report, indent=2))
        return
    for platform, locs in report.items():
        if not locs:
            continue
        print(f"== {platform} ({len(locs)} locales: {', '.join(locs)})")
        for loc, r in locs.items():
            usage = "  ".join(f"{k.replace('.txt', '')} {v['chars']}/{v['limit']}" for k, v in r["fields"].items())
            print(f"[{loc}] {usage}")
            print(f"    screenshots: {r['screenshots']} {' '.join(r['screenshot_sizes'])}")
            if r.get("density"):
                print("    density: " + ", ".join(f"{k}={v}" for k, v in r["density"].items()))
            for fl in r["flags"]:
                print("    ! " + fl)


if __name__ == "__main__":
    main()
