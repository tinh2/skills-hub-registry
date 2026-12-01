#!/usr/bin/env python3
"""Verify generated app icons for the app-icon skill (Phase 4).

Reads PNG and ICO headers directly (no image libraries) and checks, for
every platform found under the project root:
  - iOS AppIcon.appiconset: every Contents.json entry has a file whose pixel
    size equals size x scale; the 1024 App Store icon has no alpha channel.
  - Android res/mipmap-*: ic_launcher*.png at 48/72/96/144/192 px
    (adaptive foreground/background at 108/162/216/324/432 px), and the
    mipmap-anydpi-v26 adaptive XML references.
  - Web: manifest icons match their declared sizes; favicon.ico sizes;
    apple-touch-icon 180x180.
  - Any file named like icon-192.png / *_1024.png matches its name.
Python stdlib only, no network.

Usage:
  check_icons.py [PROJECT_DIR] [--json]
  check_icons.py --size FILE.png        print one file's dimensions
"""
import argparse
import json
import os
import re
import struct
import sys

SKIP = {"node_modules", ".git", "build", "dist", "Pods", ".dart_tool", ".gradle", "DerivedData", ".next", "target"}
DENSITY = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def png_info(path):
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    w, h, _depth, ctype = struct.unpack(">IIBB", head[16:26])
    alpha = ctype in (4, 6)
    if not alpha:  # palette/truecolor may still carry a tRNS chunk
        with open(path, "rb") as fh:
            alpha = b"tRNS" in fh.read(1 << 16)
    return {"w": w, "h": h, "alpha": alpha}


def ico_sizes(path):
    with open(path, "rb") as fh:
        data = fh.read(6 + 16 * 64)
    if len(data) < 6 or data[:4] != b"\x00\x00\x01\x00":
        return None
    n = struct.unpack("<H", data[4:6])[0]
    return sorted({(data[6 + i * 16] or 256) for i in range(n) if 6 + i * 16 < len(data)})


class Report:
    def __init__(self):
        self.ok, self.problems = [], []

    def check(self, cond, where, msg_ok, msg_bad):
        (self.ok if cond else self.problems).append(f"{where}: {msg_ok if cond else msg_bad}")


def check_ios(root, rep):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP]
        if not d.endswith(".appiconset") or "Contents.json" not in files:
            continue
        try:
            contents = json.load(open(os.path.join(d, "Contents.json"), encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            rep.problems.append(f"{d}/Contents.json: unreadable ({exc})")
            continue
        for img in contents.get("images", []):
            size, scale, fn = img.get("size", ""), img.get("scale", "1x"), img.get("filename")
            label = f"{os.path.relpath(d, root)} {img.get('idiom', '')} {size}@{scale}" + (" (dark/tinted)" if img.get("appearances") else "")
            if not fn:
                rep.problems.append(f"{label}: no filename in Contents.json")
                continue
            p = os.path.join(d, fn)
            if not os.path.exists(p):
                rep.problems.append(f"{label}: {fn} missing")
                continue
            info = png_info(p)
            m = re.match(r"([\d.]+)x([\d.]+)", size)
            if not info or not m:
                rep.problems.append(f"{label}: {fn} is not a PNG or size is malformed")
                continue
            want = round(float(m.group(1)) * float(scale.rstrip("x") or 1))
            rep.check(info["w"] == want and info["h"] == want, f"{label} {fn}", f"{want}x{want} ok",
                      f"is {info['w']}x{info['h']}, expected {want}x{want}")
            if want == 1024 and img.get("idiom") in ("ios-marketing", "universal") and not img.get("appearances"):
                rep.check(not info["alpha"], f"{label} {fn}", "no alpha (App Store safe)",
                          "has an alpha channel; App Store Connect rejects transparent 1024 icons")


def check_android(root, rep):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP]
        base = os.path.basename(d)
        m = re.fullmatch(r"mipmap-(m|h|xh|xxh|xxxh)dpi", base)
        if m:
            scale = DENSITY[m.group(1) + "dpi"]
            for f in sorted(files):
                if not (f.startswith("ic_launcher") and f.endswith(".png")):
                    continue
                info = png_info(os.path.join(d, f))
                adaptive = "foreground" in f or "background" in f or "monochrome" in f
                want = round((108 if adaptive else 48) * scale)
                rep.check(bool(info) and info["w"] == want and info["h"] == want, f"{os.path.relpath(d, root)}/{f}",
                          f"{want}x{want} ok", f"is {info and info['w']}x{info and info['h']}, expected {want}x{want}")
        if base == "mipmap-anydpi-v26":
            for f in files:
                if f.endswith(".xml"):
                    text = open(os.path.join(d, f), encoding="utf-8", errors="replace").read()
                    res = os.path.dirname(d)
                    for kind, name in re.findall(r"@(mipmap|drawable|color)/(\w+)", text):
                        found = any(
                            os.path.exists(os.path.join(res, x, name + ext))
                            for x in os.listdir(res) if x.startswith(kind if kind != "color" else "values")
                            for ext in (".png", ".xml", ".webp")
                        ) or (kind == "color" and any(
                            re.search(rf'name="{name}"', open(os.path.join(res, x, y), encoding="utf-8", errors="replace").read())
                            for x in os.listdir(res) if x.startswith("values")
                            for y in os.listdir(os.path.join(res, x)) if y.endswith(".xml")))
                        rep.check(found, f"{os.path.relpath(d, root)}/{f}", f"@{kind}/{name} resolves", f"@{kind}/{name} not found")


def check_web(root, rep):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP]
        for f in files:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root)
            if f in ("manifest.json", "site.webmanifest", "manifest.webmanifest"):
                try:
                    man = json.load(open(p, encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    continue
                if not isinstance(man, dict) or "icons" not in man:
                    continue
                for icon in man["icons"]:
                    src = icon.get("src", "").split("?")[0]
                    cand = [os.path.join(d, src.lstrip("/")), os.path.join(root, "public", src.lstrip("/")), os.path.join(root, src.lstrip("/"))]
                    ip = next((c for c in cand if os.path.exists(c)), None)
                    if not ip:
                        rep.problems.append(f"{rel}: icon {src} not found")
                        continue
                    info = png_info(ip)
                    want = icon.get("sizes", "").split()[0] if icon.get("sizes") else ""
                    got = f"{info['w']}x{info['h']}" if info else "not a PNG"
                    rep.check(got == want, f"{rel} -> {src}", f"{want} ok", f"declared {want}, file is {got}")
                sizes = {s for i in man["icons"] for s in i.get("sizes", "").split()}
                rep.check({"192x192", "512x512"} <= sizes, rel, "has 192 and 512 icons", "PWA install needs 192x192 and 512x512 icons")
            elif f == "favicon.ico":
                s = ico_sizes(p)
                rep.check(bool(s), rel, f"contains {s}", "not a valid ICO file")
            elif f == "apple-touch-icon.png":
                info = png_info(p)
                rep.check(bool(info) and info["w"] == info["h"] == 180, rel, "180x180 ok", f"is {info and info['w']}x{info and info['h']}, expected 180x180")


def check_named(root, rep):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.endswith(".appiconset") and not x.startswith("mipmap-")]
        for f in files:
            m = re.search(r"[-_@](\d{2,4})(?:x(\d{2,4}))?\.png$", f) if re.search(r"icon|logo", f, re.I) else None
            if not m:
                continue
            want_w = int(m.group(1))
            want_h = int(m.group(2) or want_w)
            info = png_info(os.path.join(d, f))
            if info:
                rep.check(info["w"] == want_w and info["h"] == want_h, os.path.relpath(os.path.join(d, f), root),
                          f"{want_w}x{want_h} ok", f"name says {want_w}x{want_h}, file is {info['w']}x{info['h']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--size", metavar="FILE")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.size:
        info = png_info(args.size)
        print(f"{info['w']}x{info['h']} alpha={info['alpha']}" if info else (f"ICO sizes {ico_sizes(args.size)}" if ico_sizes(args.size) else "not a PNG/ICO"))
        return
    rep = Report()
    for fn in (check_ios, check_android, check_web, check_named):
        fn(args.root, rep)
    if args.json:
        json.dump({"ok": rep.ok, "problems": rep.problems}, sys.stdout, indent=2)
        print()
    else:
        print(f"Checked {len(rep.ok) + len(rep.problems)} items: {len(rep.ok)} ok, {len(rep.problems)} problems")
        for p in rep.problems:
            print("  PROBLEM " + p)
        if not rep.problems and not rep.ok:
            print("  No icon assets found under " + args.root)
    sys.exit(1 if rep.problems else 0)


if __name__ == "__main__":
    main()
