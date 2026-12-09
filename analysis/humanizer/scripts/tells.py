#!/usr/bin/env python3
"""Count AI-writing tells in a text and, with --against, list facts a rewrite added.

  python3 tells.py draft.md                      # scan one text
  python3 tells.py rewrite.md --against draft.md # scan + check the rewrite invented nothing
  python3 tells.py draft.md --mode email --json  # machine-readable, email-specific tells

Standard library only. Reads a file path or "-" for stdin. Exit 0 when the text
passes (or with --report-only), 1 when it fails a check, 2 on bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys

# Phrase lists. Lowercase; matched on word boundaries. Keep each list to tells
# that are rare in edited human prose, so a hit is worth a look.
COMMON = {
    "filler": [
        "in today's fast-paced world", "in today's digital age", "in the ever-evolving",
        "it's important to note", "it is important to note", "it's worth noting",
        "it is worth noting", "let's dive in", "let's dive into", "dive deep into",
        "at the end of the day", "in conclusion", "in summary", "when it comes to",
        "whether you're a", "the world of", "plays a crucial role", "plays a vital role",
        "a testament to", "navigate the complexities", "in the realm of",
        "here's the thing", "the bottom line is", "it goes without saying",
        "needless to say", "first and foremost", "last but not least",
    ],
    "assistant": [
        "great question", "certainly!", "absolutely!", "i hope this helps",
        "hope this helps", "feel free to", "let me know if you have any questions",
        "as an ai", "i'd be happy to", "let me explain", "here's a breakdown",
        "here is a breakdown", "here's the humanized version", "here's a rewritten version",
    ],
    "hedge": [
        "on the other hand", "it depends", "your mileage may vary", "arguably",
        "to some extent", "in many ways", "it could be argued", "may or may not",
        "there are pros and cons", "both have their merits",
    ],
    "buzzword": [
        "leverage", "leveraging", "synergy", "unlock", "unlocking", "seamless",
        "seamlessly", "robust", "cutting-edge", "game-changer", "game-changing",
        "revolutionize", "revolutionizing", "empower", "empowering", "elevate",
        "supercharge", "harness", "streamline", "best-in-class", "world-class",
        "next level", "next-level", "holistic", "paradigm", "delve", "delves",
        "tapestry", "landscape", "ever-evolving", "pivotal", "crucial", "foster",
        "fostering", "embark", "realm", "underscore", "underscores", "showcasing",
        "boasts", "meticulous", "meticulously", "intricate", "transformative",
    ],
    "transition": ["moreover,", "furthermore,", "additionally,", "consequently,", "ultimately,"],
}
MODE = {
    "email": [
        "i hope this email finds you well", "i hope you're doing well", "i wanted to reach out",
        "just circling back", "just following up", "touching base", "i'd love to",
        "please don't hesitate", "at your earliest convenience", "looking forward to hearing from you",
    ],
    "marketing": [
        "take your", "to the next level", "say goodbye to", "look no further",
        "whether you're", "get started today", "learn more", "join thousands",
        "designed to help", "all-in-one", "the ultimate", "like never before",
    ],
    "docs": [
        "simply", "just run", "easily", "it's easy to", "straightforward",
        "out of the box", "under the hood", "powerful", "comprehensive",
    ],
    "social": [
        "here's what i learned", "let that sink in", "read that again", "game changer",
        "this is huge", "unpopular opinion", "a thread", "🧵", "agree?",
    ],
}
MODE["general"] = []

CONTRAST = re.compile(
    r"\b(?:isn'?t|is not|aren'?t|are not|wasn'?t|it'?s not|this is not|that'?s not)\s+(?:just|only|about|merely)?\s*[^.?!\n]{1,60}?[,;—–-]+\s*(?:it'?s|they'?re|but|it is)\b",
    re.I,
)
NOT_X_BUT_Y = re.compile(r"\bnot\s+(?:just|only|merely)\s+[^.?!\n]{1,50}?,?\s+but\s+(?:also\s+)?", re.I)
TRICOLON = re.compile(r"\b(\w+(?:\s\w+)?),\s+(\w+(?:\s\w+)?),?\s+and\s+(\w+(?:\s\w+)?)\b", re.I)
BOLD_LEAD = re.compile(r"^\s*(?:[-*•]|\d+\.)\s+\*\*[^*]{1,40}:?\*\*:?", re.M)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
EM_DASH = re.compile(r"—|\s--\s")
STOCK_CADENCE = re.compile(
    r"\bwas nice\.\s+[^.]{1,40}\bw(?:as|ere) the real\b|isn'?t a badge of honou?r|\band that'?s (okay|ok)\b|^\s*here'?s why\b|\bspoiler( alert)?:|\bthe secret\?|\bthe result\?|\bthe best part\?",
    re.I | re.M,
)
QUESTION_OPENER = re.compile(r"(?:^|\n)\s*(?:ever wondered|what if|have you ever|why does)\b[^?\n]*\?", re.I)
NUMBER = re.compile(r"(?<![\w.])(?:\$|€|£)?\d[\d,]*(?:\.\d+)?\s?(?:%|percent|x|k|m|bn|million|billion)?", re.I)
NAME = re.compile(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+)+|[A-Z]{2,5}s?)\b")
QUOTE = re.compile(r"[\"“]([^\"”]{8,})[\"”]")


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return re.sub(r"`[^`]*`", " ", text)


def sentences(text: str) -> list[str]:
    flat = re.sub(r"^\s*(?:[-*•]|\d+\.|#+)\s+", "", text, flags=re.M)
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", flat)
    return [p.strip() for p in parts if len(p.split()) >= 2]


def count_phrases(low: str, phrases: list[str]) -> dict[str, int]:
    hits = {}
    for p in phrases:
        pat = re.escape(p)
        if p[0].isalnum():
            pat = r"\b" + pat
        if p[-1].isalnum():
            pat += r"\b"
        n = len(re.findall(pat, low))
        if n:
            hits[p] = n
    return hits


def facts(text: str) -> set[str]:
    out = set()
    for m in NUMBER.finditer(text):
        v = re.sub(r"[\s,]", "", m.group(0)).lower()
        if v.strip("$€£") and v not in {"1", "2", "3"}:
            out.add(v)
    for m in NAME.finditer(text):
        out.add(re.sub(r"^(The|A|An|Our|Your|This|That)[ \t]+", "", m.group(1)))
    for m in QUOTE.finditer(text):
        out.add('"' + m.group(1).strip() + '"')
    return out


def scan(text: str, mode: str) -> dict:
    body = strip_code(text)
    low = body.lower()
    words = len(re.findall(r"\b[\w'’-]+\b", body))
    sents = sentences(body)
    lens = [len(s.split()) for s in sents]
    cats = {k: count_phrases(low, v) for k, v in COMMON.items()}
    cats["mode:" + mode] = count_phrases(low, MODE[mode])
    patterns = {
        "contrast_framing": len(CONTRAST.findall(body)) + len(NOT_X_BUT_Y.findall(body)),
        "tricolon": len(TRICOLON.findall(body)),
        "bold_lead_bullets": len(BOLD_LEAD.findall(text)),
        "emoji": len(EMOJI.findall(body)),
        "question_opener": len(QUESTION_OPENER.findall(body)),
        "stock_cadence": len(STOCK_CADENCE.findall(body)),
    }
    em = len(EM_DASH.findall(body))
    phrase_total = sum(sum(d.values()) for d in cats.values())
    # Tricolons and bold-lead bullets are normal in moderation; count only the excess.
    pattern_total = (
        patterns["contrast_framing"]
        + max(0, patterns["tricolon"] - max(1, words // 300))
        + max(0, patterns["bold_lead_bullets"] - 2)
        + patterns["emoji"]
        + patterns["question_opener"]
        + patterns["stock_cadence"]
    )
    per100 = 100 * (phrase_total + pattern_total) / max(words, 1)
    stdev = statistics.pstdev(lens) if len(lens) >= 2 else 0.0
    checks = {
        "tell_density": per100 <= 0.5,
        "em_dashes": em <= max(1, words // 200),
        "rhythm": len(lens) < 8 or (stdev >= 5.0 and min(lens) <= 8),
        "no_assistant_framing": not cats["assistant"],
    }
    return {
        "words": words,
        "sentences": len(lens),
        "sentence_len": {
            "mean": round(statistics.mean(lens), 1) if lens else 0,
            "stdev": round(stdev, 1),
            "short_le8": sum(1 for n in lens if n <= 8),
            "long_ge25": sum(1 for n in lens if n >= 25),
        },
        "em_dashes": em,
        "phrases": {k: v for k, v in cats.items() if v},
        "patterns": {k: v for k, v in patterns.items() if v},
        "tells": phrase_total + pattern_total,
        "tells_per_100_words": round(per100, 2),
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="text file to scan, or - for stdin")
    ap.add_argument("--against", help="the original draft; lists facts the scanned text added")
    ap.add_argument("--mode", default="general", choices=sorted(MODE))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--report-only", action="store_true", help="always exit 0")
    a = ap.parse_args()
    try:
        text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
        orig = open(a.against, encoding="utf-8").read() if a.against else None
    except OSError as e:
        print(f"tells.py: {e}", file=sys.stderr)
        return 2
    if not text.strip():
        print("tells.py: the text is empty", file=sys.stderr)
        return 2
    r = scan(text, a.mode)
    if orig is not None:
        src = facts(orig)
        low_orig = orig.lower()
        added = sorted(f for f in facts(text) if f not in src and f.strip('"').lower() not in low_orig)
        r["added_facts"] = added
        r["checks"]["no_added_facts"] = not added
        before = scan(orig, a.mode)
        r["before"] = {k: before[k] for k in ("words", "tells", "tells_per_100_words", "em_dashes")}
        r["before"]["stdev"] = before["sentence_len"]["stdev"]
    r["pass"] = all(r["checks"].values())
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        sl = r["sentence_len"]
        print(f"words {r['words']}  sentences {r['sentences']}  mean {sl['mean']}  stdev {sl['stdev']}  "
              f"short {sl['short_le8']}  long {sl['long_ge25']}  em dashes {r['em_dashes']}")
        if "before" in r:
            b = r["before"]
            print(f"before: {b['words']} words, {b['tells']} tells ({b['tells_per_100_words']}/100w), "
                  f"{b['em_dashes']} em dashes, stdev {b['stdev']}")
        print(f"tells {r['tells']} ({r['tells_per_100_words']} per 100 words)")
        for cat, hits in r["phrases"].items():
            print(f"  {cat}: " + ", ".join(f"{p} x{n}" for p, n in sorted(hits.items(), key=lambda x: -x[1])))
        for p, n in r["patterns"].items():
            print(f"  pattern {p}: {n}")
        if r.get("added_facts"):
            print("  ADDED FACTS (not in the original; cut them or confirm with the user): " + "; ".join(r["added_facts"]))
        print("checks: " + "  ".join(f"{k} {'ok' if v else 'FAIL'}" for k, v in r["checks"].items()))
        print("PASS" if r["pass"] else "FAIL")
    return 0 if (r["pass"] or a.report_only) else 1


if __name__ == "__main__":
    sys.exit(main())
