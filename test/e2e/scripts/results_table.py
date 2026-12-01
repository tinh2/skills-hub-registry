#!/usr/bin/env python3
"""Turn test-runner reports into the e2e skill's results table.

Parses JUnit XML (pytest --junitxml, jest-junit, vitest/playwright junit
reporter, go-junit-report, gotestsum, Flutter via junitreport) and
Playwright's JSON reporter, then prints the "# | Category | Test | File |
Status | Error Summary" table, per-category totals and the failing files to
re-run. Python stdlib only (xml.etree), reads local files, no network.

Usage:
  results_table.py [CATEGORY=]REPORT [...] [--previous prev.json] [--save cur.json] [--json]

  backend=reports/api.xml frontend=playwright.json   label each report
  --save results.json      store this run for the next iteration
  --previous results.json  mark tests that failed before and pass now as "Fixed"
"""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET


def first_line(text, limit=140):
    text = (text or "").strip()
    line = next((l.strip() for l in text.splitlines() if l.strip()), "")
    line = re.sub(r"\x1b\[[0-9;]*m", "", line)
    return line[: limit - 3] + "..." if len(line) > limit else line


def from_junit(path, category):
    rows = []
    root = ET.parse(path).getroot()
    for case in root.iter("testcase"):
        name = case.get("name", "?")
        file = case.get("file") or case.get("classname", "")
        status, err = "PASS", ""
        for tag, st in (("failure", "FAIL"), ("error", "ERROR"), ("skipped", "SKIP")):
            el = case.find(tag)
            if el is not None:
                status = st
                err = first_line(el.get("message") or el.text or "")
                break
        rows.append({"category": category, "test": name, "file": file, "status": status, "error": err,
                     "time": float(case.get("time") or 0)})
    return rows


def from_playwright(data, category):
    rows = []

    def walk(suite, file):
        file = suite.get("file") or file
        for spec in suite.get("specs", []):
            for t in spec.get("tests", []):
                results = t.get("results", [])
                last = results[-1] if results else {}
                st = {"passed": "PASS", "failed": "FAIL", "timedOut": "FAIL", "interrupted": "ERROR",
                      "skipped": "SKIP"}.get(last.get("status"), "SKIP" if t.get("status") == "skipped" else "ERROR")
                if st == "PASS" and len(results) > 1:
                    st = "FLAKY"
                err = first_line((last.get("error") or {}).get("message", "")) if st in ("FAIL", "ERROR") else ""
                title = spec.get("title", "?") + (f" [{t.get('projectName')}]" if t.get("projectName") else "")
                rows.append({"category": category, "test": title, "file": spec.get("file") or file, "status": st,
                             "error": err, "time": sum(r.get("duration", 0) for r in results) / 1000})
        for child in suite.get("suites", []):
            walk(child, file)

    for s in data.get("suites", []):
        walk(s, s.get("file", ""))
    return rows


def load(spec):
    category, _, path = spec.rpartition("=") if "=" in spec and not os.path.exists(spec) else ("", "", spec)
    category = category or os.path.splitext(os.path.basename(path))[0]
    with open(path, "rb") as fh:
        head = fh.read(200).lstrip()
    if head.startswith(b"{"):
        with open(path, encoding="utf-8") as fh:
            return from_playwright(json.load(fh), category)
    return from_junit(path, category)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reports", nargs="+")
    ap.add_argument("--previous")
    ap.add_argument("--save")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    rows = []
    for spec in args.reports:
        try:
            rows += load(spec)
        except (OSError, ET.ParseError, json.JSONDecodeError) as exc:
            sys.exit(f"cannot read {spec}: {exc}")

    if args.previous and os.path.exists(args.previous):
        prev = json.load(open(args.previous, encoding="utf-8"))
        before = {(r["category"], r["file"], r["test"]): r for r in prev.get("rows", [])}
        iteration = prev.get("iteration", 0) + 1
        for r in rows:
            p = before.get((r["category"], r["file"], r["test"]))
            if p and p["status"] in ("FAIL", "ERROR") and r["status"] == "PASS":
                r["status"] = "PASS"
                r["error"] = f"Fixed in iteration {iteration}"
            elif p and p["status"] == "PASS" and r["status"] in ("FAIL", "ERROR"):
                r["error"] = "REGRESSION: " + r["error"]
    else:
        iteration = 0

    totals = {}
    for r in rows:
        t = totals.setdefault(r["category"], {"PASS": 0, "FAIL": 0, "ERROR": 0, "SKIP": 0, "FLAKY": 0})
        t[r["status"]] += 1
    failing_files = sorted({r["file"] for r in rows if r["status"] in ("FAIL", "ERROR") and r["file"]})

    if args.save:
        with open(args.save, "w", encoding="utf-8") as fh:
            json.dump({"iteration": iteration, "rows": rows}, fh, indent=2)
    if args.json:
        json.dump({"rows": rows, "totals": totals, "failing_files": failing_files}, sys.stdout, indent=2)
        print()
    else:
        order = {"FAIL": 0, "ERROR": 1, "FLAKY": 2, "SKIP": 3, "PASS": 4}
        rows_sorted = sorted(rows, key=lambda r: (order[r["status"]], r["category"], r["file"], r["test"]))
        print("| # | Category | Test | File | Status | Error Summary |")
        print("|---|----------|------|------|--------|---------------|")
        for i, r in enumerate(rows_sorted, 1):
            cell = lambda s: str(s).replace("|", "\\|")
            print(f"| {i} | {cell(r['category'])} | {cell(r['test'])} | {cell(r['file'])} | {r['status']} | {cell(r['error'])} |")
        print("\n| Category | Pass | Fail | Error | Flaky | Skip | Total |")
        print("|---|---|---|---|---|---|---|")
        for c, t in totals.items():
            print(f"| {c} | {t['PASS']} | {t['FAIL']} | {t['ERROR']} | {t['FLAKY']} | {t['SKIP']} | {sum(t.values())} |")
        if failing_files:
            print("\nFiles to re-run: " + " ".join(failing_files))
    sys.exit(1 if failing_files else 0)


if __name__ == "__main__":
    main()
