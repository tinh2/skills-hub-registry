#!/usr/bin/env python3
"""Structural inspector for the office-suite skill's verification phase.

Re-opens delivered .docx, .pptx, .xlsx and .pdf files with the Python
standard library only (zipfile + XML; no python-docx/openpyxl needed) and
reports the facts Phase 3 asserts on: docx headings, table sizes, word count
and footer page-number fields; pptx slide count, titles, charts, tables and
notes; xlsx sheet names, header row, formula cell count, number formats,
frozen panes and autofilter; pdf page count and title metadata. With
--expect it checks a JSON expectation file and exits 1 on any mismatch.

Usage:
  office_inspect.py FILE [FILE ...] [--json] [--expect expect.json]

expect.json keys (all optional), per file basename:
  {"report.docx": {"headings": ["Intro", "Results"], "tables": 2},
   "deck.pptx": {"slides": 8, "titles": ["..."]},
   "data.xlsx": {"sheets": ["Data", "Summary"], "min_formulas": 3},
   "out.pdf": {"pages": 4}}
"""
import argparse
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def text_of(el, tag):
    return "".join(t.text or "" for t in el.iter(tag))


def docx(z):
    doc = ET.fromstring(z.read("word/document.xml"))
    styles = {}
    if "word/styles.xml" in z.namelist():
        for st in ET.fromstring(z.read("word/styles.xml")).iter(W + "style"):
            n = st.find(W + "name")
            styles[st.get(W + "styleId")] = n.get(W + "val") if n is not None else ""
    heads, words = [], 0
    for p in doc.iter(W + "p"):
        t = text_of(p, W + "t")
        words += len(t.split())
        ps = p.find(f"{W}pPr/{W}pStyle")
        name = styles.get(ps.get(W + "val"), ps.get(W + "val")) if ps is not None else ""
        m = re.match(r"(?i)heading\s*(\d)|title$", name or "")
        if m and t.strip():
            heads.append({"level": int(m.group(1)) if m.group(1) else 0, "text": t.strip()})
    tables = []
    for tb in doc.iter(W + "tbl"):
        rows = tb.findall(W + "tr")
        tables.append({"rows": len(rows), "cols": max((len(r.findall(W + "tc")) for r in rows), default=0)})
    footers = [n for n in z.namelist() if re.match(r"word/footer\d*\.xml", n)]
    page_num = any(re.search(rb"PAGE", z.read(f)) for f in footers)
    headers = [n for n in z.namelist() if re.match(r"word/header\d*\.xml", n)]
    toc = b"TOC \\" in z.read("word/document.xml")
    return {"headings": heads, "tables": tables, "words": words, "footer_page_number": page_num,
            "has_header": bool(headers), "toc_field": toc}


def pptx(z):
    names = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                   key=lambda n: int(re.search(r"(\d+)", n.rsplit("/", 1)[1]).group(1)))
    slides = []
    for i, n in enumerate(names, 1):
        x = ET.fromstring(z.read(n))
        title = ""
        for sp in x.iter(P + "sp"):
            ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
            if ph is not None and ph.get("type") in ("title", "ctrTitle"):
                title = text_of(sp, A + "t").strip()
                break
        raw = z.read(n)
        rels = n.replace("slides/", "slides/_rels/") + ".rels"
        rel = z.read(rels) if rels in z.namelist() else b""
        sizes = [int(s.get("sz")) / 100 for s in x.iter(A + "rPr") if s.get("sz")]
        slides.append({"n": i, "title": title, "chart": b"/chart" in rel, "table": b"<a:tbl>" in raw,
                       "picture": b"<p:pic>" in raw, "notes": b"notesSlide" in rel,
                       "min_font_pt": min(sizes) if sizes else None})
    return {"slides": len(slides), "titles": [s["title"] for s in slides], "detail": slides}


def xlsx(z):
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        shared = [text_of(si, S + "t") for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(S + "si")]
    numfmt_ids = []
    if "xl/styles.xml" in z.namelist():
        st = ET.fromstring(z.read("xl/styles.xml"))
        xfs = st.find(S + "cellXfs")
        numfmt_ids = [int(x.get("numFmtId", 0)) for x in (xfs if xfs is not None else [])]
    sheets = []
    for sh in wb.iter(S + "sheet"):
        t = target[sh.get(R + "id")].lstrip("/")
        path = t if t.startswith("xl/") else "xl/" + t
        x = ET.fromstring(z.read(path))
        rows = list(x.iter(S + "row"))
        header = []
        if rows:
            for c in rows[0].findall(S + "c"):
                v = c.find(S + "v")
                isv = c.find(f"{S}is")
                val = text_of(isv, S + "t") if isv is not None else (v.text if v is not None else "")
                if c.get("t") == "s" and val:
                    val = shared[int(val)]
                header.append(val)
        cells = list(x.iter(S + "c"))
        formulas = sum(c.find(S + "f") is not None for c in cells)
        fmts = sorted({numfmt_ids[int(c.get("s"))] for c in cells
                       if c.get("s") and int(c.get("s")) < len(numfmt_ids)} - {0})
        pane = x.find(f".//{S}pane")
        sheets.append({"name": sh.get("name"), "rows": len(rows), "header": header, "formulas": formulas,
                       "number_format_ids": fmts, "frozen": pane is not None and pane.get("state") == "frozen",
                       "autofilter": x.find(S + "autoFilter") is not None,
                       "merged": len(x.findall(f"{S}mergeCells/{S}mergeCell")),
                       "has_drawing": x.find(S + "drawing") is not None})
    return {"sheets": [s["name"] for s in sheets], "min_formulas": sum(s["formulas"] for s in sheets),
            "detail": sheets}


def pdf(path):
    data = open(path, "rb").read()
    pages = len(re.findall(rb"/Type\s*/Page(?!s)", data))
    m = re.search(rb"/Title\s*\(((?:\\.|[^\\)])*)\)", data)
    fonts = len(set(re.findall(rb"/FontFile[23]?", data)))
    return {"pages": pages, "title": m.group(1).decode("latin-1") if m else None,
            "embedded_font_streams": fonts, "note": "page count is a raw scan; compressed object streams may hide pages"}


def inspect(path):
    ext = os.path.splitext(path)[1].lower()
    info = {"file": path, "size": os.path.getsize(path)}
    if ext == ".pdf":
        info.update(pdf(path))
        return info
    with zipfile.ZipFile(path) as z:
        info.update({".docx": docx, ".pptx": pptx, ".xlsx": xlsx}[ext](z))
    return info


def check(info, exp):
    errs = []
    for k, want in exp.items():
        got = info.get(k)
        if k == "headings":
            got = [h["text"] for h in info["headings"]]
            missing = [w for w in want if w not in got]
            if missing:
                errs.append(f"headings missing: {missing}")
        elif k == "tables":
            if len(info["tables"]) != want:
                errs.append(f"tables: want {want}, got {len(info['tables'])}")
        elif k == "min_formulas":
            if info["min_formulas"] < want:
                errs.append(f"formulas: want >= {want}, got {info['min_formulas']}")
        elif got != want:
            errs.append(f"{k}: want {want!r}, got {got!r}")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--expect")
    a = ap.parse_args()
    exp = json.load(open(a.expect)) if a.expect else {}
    results, failed = [], 0
    for f in a.files:
        try:
            info = inspect(f)
        except (KeyError, zipfile.BadZipFile, ET.ParseError, OSError) as e:
            info = {"file": f, "error": f"cannot open: {e}"}
        e = exp.get(os.path.basename(f))
        if e and "error" not in info:
            info["assertions"] = check(info, e) or "pass"
        if "error" in info or isinstance(info.get("assertions"), list):
            failed += 1
        results.append(info)
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"== {r['file']} ({r.get('size', 0)} bytes)")
            for k, v in r.items():
                if k not in ("file", "size", "detail"):
                    print(f"  {k}: {v}")
            for d in r.get("detail", []):
                print(f"    {d}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
