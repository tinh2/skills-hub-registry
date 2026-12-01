#!/usr/bin/env python3
"""Group dependency-audit output by severity for the owasp skill (A06).

Reads saved JSON from the package manager's own audit tool and prints one
table sorted Critical -> Low, so findings are counted exactly, not by eye.
Python stdlib only; reads local files, makes no network calls.

Supported inputs (format is auto-detected):
  npm audit --json            (npm 7+ "vulnerabilities" and npm 6 / pnpm "advisories")
  pip-audit -f json
  cargo audit --json
  npm outdated --json         (pass with --outdated: flags packages 2+ majors behind)

Usage:
  audit_summary.py AUDIT.json [AUDIT2.json ...] [--outdated OUTDATED.json] [--json]
"""
import argparse
import json
import re
import sys

ORDER = ["critical", "high", "moderate", "low", "info", "unknown"]
ALIASES = {"medium": "moderate", "informational": "info", "none": "info"}


def norm(sev):
    s = str(sev or "unknown").lower()
    return ALIASES.get(s, s if s in ORDER else "unknown")


def cvss_to_sev(score):
    try:
        v = float(score)
    except (TypeError, ValueError):
        return "unknown"
    return "critical" if v >= 9 else "high" if v >= 7 else "moderate" if v >= 4 else "low"


def from_npm7(data):
    out = []
    for name, v in data.get("vulnerabilities", {}).items():
        ids = [x.get("url", x.get("title", "")) for x in v.get("via", []) if isinstance(x, dict)]
        via_pkgs = [x for x in v.get("via", []) if isinstance(x, str)]
        fix = v.get("fixAvailable")
        if isinstance(fix, dict):
            fix = f"{fix.get('name')}@{fix.get('version')}" + (" (major)" if fix.get("isSemVerMajor") else "")
        out.append({
            "package": name, "version": v.get("range", ""), "severity": norm(v.get("severity")),
            "id": ", ".join(ids) or ("via " + ", ".join(via_pkgs) if via_pkgs else ""),
            "fix": "yes" if fix is True else (fix or "no"), "direct": bool(v.get("isDirect")),
        })
    return out


def from_npm6(data):
    out = []
    for adv in data.get("advisories", {}).values():
        versions = sorted({f.get("version", "") for f in adv.get("findings", [])})
        out.append({
            "package": adv.get("module_name", "?"), "version": ", ".join(versions),
            "severity": norm(adv.get("severity")), "id": adv.get("url") or adv.get("github_advisory_id") or str(adv.get("id", "")),
            "fix": adv.get("patched_versions") or "no", "direct": None,
        })
    return out


def from_pip_audit(data):
    deps = data.get("dependencies", data if isinstance(data, list) else [])
    out = []
    for d in deps:
        for v in d.get("vulns", []):
            out.append({
                "package": d.get("name"), "version": d.get("version", ""),
                "severity": norm(v.get("severity")),  # pip-audit usually omits severity
                "id": ", ".join([v.get("id", "")] + v.get("aliases", [])),
                "fix": ", ".join(v.get("fix_versions", [])) or "no", "direct": None,
            })
    return out


def from_cargo(data):
    out = []
    for v in data.get("vulnerabilities", {}).get("list", []):
        adv, pkg = v.get("advisory", {}), v.get("package", {})
        sev = adv.get("severity") or cvss_to_sev(adv.get("cvss_score"))
        patched = v.get("versions", {}).get("patched", [])
        out.append({
            "package": pkg.get("name"), "version": pkg.get("version", ""), "severity": norm(sev),
            "id": adv.get("id", ""), "fix": ", ".join(patched) or "no", "direct": None,
        })
    return out


def parse(data):
    if isinstance(data, dict) and "vulnerabilities" in data and isinstance(data["vulnerabilities"], dict) and "list" in data["vulnerabilities"]:
        return "cargo audit", from_cargo(data)
    if isinstance(data, dict) and "vulnerabilities" in data:
        return "npm audit (v7+)", from_npm7(data)
    if isinstance(data, dict) and "advisories" in data:
        return "npm/pnpm audit (v6 format)", from_npm6(data)
    if (isinstance(data, dict) and "dependencies" in data) or isinstance(data, list):
        return "pip-audit", from_pip_audit(data)
    raise ValueError("unrecognised audit JSON (expected npm/pnpm audit, pip-audit or cargo audit output)")


def major(v):
    m = re.search(r"(\d+)", str(v or ""))
    return int(m.group(1)) if m else None


def outdated(data, min_behind):
    out = []
    for name, v in sorted(data.items()):
        cur, latest = major(v.get("current")), major(v.get("latest"))
        if cur is not None and latest is not None and latest - cur >= min_behind:
            out.append({"package": name, "current": v.get("current"), "latest": v.get("latest"), "majors_behind": latest - cur})
    return sorted(out, key=lambda x: -x["majors_behind"])


def load(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read().strip()
    # some tools print a banner before the JSON
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=0)
    return json.loads(text[start:])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audits", nargs="*")
    ap.add_argument("--outdated", help="npm outdated --json output")
    ap.add_argument("--majors", type=int, default=2, help="majors behind to flag (default 2)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not args.audits and not args.outdated:
        ap.error("give at least one audit JSON file or --outdated")

    rows, sources = [], []
    for path in args.audits:
        kind, items = parse(load(path))
        sources.append(f"{path}: {kind}, {len(items)} findings")
        rows.extend(items)
    rows.sort(key=lambda r: (ORDER.index(r["severity"]), r["package"] or ""))
    counts = {s: sum(1 for r in rows if r["severity"] == s) for s in ORDER}
    old = outdated(load(args.outdated), args.majors) if args.outdated else []

    if args.json:
        json.dump({"sources": sources, "counts": counts, "findings": rows, "outdated": old}, sys.stdout, indent=2)
        print()
        return
    for s in sources:
        print(s)
    print("\nSeverity counts: " + ", ".join(f"{k} {v}" for k, v in counts.items() if v))
    if rows:
        print("\n| Severity | Package | Version | Advisory | Fix |")
        print("|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['severity'].capitalize()} | {r['package']} | {r['version']} | {r['id']} | {r['fix']} |")
    if any(r["severity"] == "unknown" for r in rows):
        print("\nNote: 'unknown' severity means the tool did not report one (pip-audit often omits it); look the advisory up before rating.")
    if args.outdated:
        print(f"\nDependencies {args.majors}+ major versions behind: {len(old)}")
        for o in old:
            print(f"  {o['package']}: {o['current']} -> {o['latest']} ({o['majors_behind']} majors)")


if __name__ == "__main__":
    main()
