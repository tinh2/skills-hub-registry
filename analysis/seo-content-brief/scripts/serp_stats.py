#!/usr/bin/env python3
"""Competitor benchmark and draft checker for the seo-content-brief skill.

Reads competitor pages you saved locally (HTML, Markdown or text) and reports,
per page and as medians: word count, H2/H3 counts, question-style headings,
schema.org types from JSON-LD, FAQ question count, and candidate entities
(repeated capitalized phrases). With --entities FILE (one entity per line) it
counts which listed entities each page mentions; with --draft FILE it checks a
draft against the brief rules (answer in first 60 words, >=15 entities, FAQ
>=5 questions, FAQ answers <=60 words). Never fetches anything. Stdlib only.

Usage:
  serp_stats.py PAGE [PAGE ...] [--entities FILE] [--draft FILE] [--json]
"""
import argparse, html, json, os, re, statistics, sys
from collections import Counter

TAG = re.compile(r"<[^>]+>")
SCRIPT = re.compile(r"<(script|style|noscript)\b[^>]*>.*?</\1>", re.S | re.I)
LDJSON = re.compile(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", re.S | re.I)
HTML_H = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1>", re.S | re.I)
MD_H = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$", re.M)
ENTITY = re.compile(r"\b([A-Z][a-zA-Z0-9&'-]*(?:[ \t]+(?:of[ \t]+|de[ \t]+)?[A-Z][a-zA-Z0-9&'-]*)*)")
STOP = {"The", "A", "An", "This", "That", "It", "In", "On", "For", "If", "When", "How", "What", "Why",
        "We", "You", "Your", "Our", "I", "And", "But", "Or", "To", "Is", "Are", "With", "Yes", "No", "FAQ"}


def schema_types(obj, out):
    if isinstance(obj, dict):
        t = obj.get("@type")
        for x in (t if isinstance(t, list) else [t]):
            if isinstance(x, str):
                out.add(x)
        for v in obj.values():
            schema_types(v, out)
    elif isinstance(obj, list):
        for v in obj:
            schema_types(v, out)


def parse(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    is_html = bool(re.search(r"<(html|body|p|div|h[1-6])\b", raw, re.I))
    types = set()
    if is_html:
        for block in LDJSON.findall(raw):
            try:
                schema_types(json.loads(block), types)
            except ValueError:
                pass
        heads = [(int(l), html.unescape(TAG.sub("", t)).strip()) for l, t in HTML_H.findall(raw)]
        text = html.unescape(TAG.sub("\n", SCRIPT.sub(" ", raw)))
    else:
        heads = [(len(h), t.strip()) for h, t in MD_H.findall(raw)]
        text = re.sub(r"```.*?```", " ", raw, flags=re.S)
        text = re.sub(r"[#*_>`\[\]()]", " ", text)
    return raw, text, heads, types


def entities(text):
    c = Counter()
    for m in ENTITY.findall(text):
        parts = m.split()
        while parts and parts[0] in STOP:
            parts.pop(0)
        m = " ".join(parts).strip(" '-")
        if m and m not in STOP and len(m) > 2:
            c[m] += 1
    return c


def faq_items(raw, heads):
    qs = [t for _, t in heads if t.rstrip().endswith("?")]
    return qs


def analyze(path, wanted):
    raw, text, heads, types = parse(path)
    words = text.split()
    ents = entities(text)
    low = text.lower()
    r = {
        "file": path, "words": len(words),
        "h2": sum(1 for l, _ in heads if l == 2), "h3": sum(1 for l, _ in heads if l == 3),
        "question_headings": len(faq_items(raw, heads)),
        "schema_types": sorted(types),
        "candidate_entities": len([e for e, n in ents.items() if n >= 2]),
        "top_entities": [e for e, _ in ents.most_common(12)],
        "lead_60_words": " ".join(words[:60]),
    }
    if wanted:
        hit = [e for e in wanted if e.lower() in low]
        r["listed_entities_hit"] = len(hit)
        r["listed_entities_missing"] = [e for e in wanted if e not in hit]
    return r


def check_draft(path, wanted):
    raw, text, heads, _ = parse(path)
    words = text.split()
    issues = []
    qs = faq_items(raw, heads)
    if len(qs) < 5:
        issues.append(f"FAQ has {len(qs)} question headings (need >= 5)")
    # FAQ answer length: text between a question heading and the next heading (markdown only)
    if not re.search(r"<h[1-6]", raw, re.I):
        parts = re.split(r"^#{1,6}\s+", raw, flags=re.M)
        for p in parts:
            first, _, body = p.partition("\n")
            if first.strip().endswith("?"):
                n = len(body.split())
                if n > 60:
                    issues.append(f"FAQ answer over 60 words ({n}): {first.strip()[:60]}")
    if wanted:
        hit = [e for e in wanted if e.lower() in text.lower()]
        if len(hit) < 15:
            issues.append(f"only {len(hit)} listed entities present (target >= 15)")
    else:
        n = len([e for e, c in entities(text).items() if c >= 1])
        if n < 15:
            issues.append(f"only ~{n} candidate entities (target >= 15)")
    return {"file": path, "words": len(words), "lead_60_words": " ".join(words[:60]), "issues": issues}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--entities")
    ap.add_argument("--draft")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    wanted = []
    if a.entities:
        wanted = [l.strip() for l in open(a.entities, encoding="utf-8") if l.strip() and not l.startswith("#")]
    out = {"pages": [analyze(p, wanted) for p in a.pages if os.path.isfile(p)]}
    if out["pages"]:
        med = lambda k: statistics.median(p[k] for p in out["pages"])
        st = Counter(t for p in out["pages"] for t in p["schema_types"])
        out["median"] = {"words": med("words"), "h2": med("h2"), "candidate_entities": med("candidate_entities"),
                         "question_headings": med("question_headings")}
        lo, hi = int(out["median"]["words"] * 0.9), int(out["median"]["words"] * 1.1)
        out["target_length"] = f"{lo}-{hi} words"
        out["schema_types_by_pages"] = dict(st.most_common())
    if a.draft:
        out["draft"] = check_draft(a.draft, wanted)
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        for p in out["pages"]:
            extra = f" listed={p['listed_entities_hit']}/{len(wanted)}" if wanted else ""
            print(f"{p['file']}: {p['words']} words, H2 {p['h2']}, H3 {p['h3']}, Q-heads {p['question_headings']}, "
                  f"entities~{p['candidate_entities']}{extra}, schema {','.join(p['schema_types']) or '-'}")
        if "median" in out:
            m = out["median"]
            print(f"MEDIAN: {m['words']} words, H2 {m['h2']}, entities~{m['candidate_entities']}; "
                  f"target length {out['target_length']}; schema {out['schema_types_by_pages']}")
        if "draft" in out:
            d = out["draft"]
            print(f"DRAFT {d['file']}: {d['words']} words")
            print("  lead: " + d["lead_60_words"][:200])
            for i in d["issues"] or ["no issues"]:
                print("  - " + i)
    return 1 if out.get("draft", {}).get("issues") else 0


if __name__ == "__main__":
    sys.exit(main())
