#!/usr/bin/env python3
"""WMS signal inventory and order-profile calculator for the warehouse-ops skill.

scan PATH      Greps a codebase for warehouse concepts and reports, per signal,
               the number of hits and the first files: WMS platforms, picking
               strategies, allocation rules (FIFO/FEFO/LIFO), receiving and
               putaway, tracking tech (GS1, RFID, LPN, lot/serial), cycle
               counting, adjustments, labor, integrations (EDI 940/943/944/945/856,
               ERP/TMS/OMS, queues) and automation (AS/RS, AMR/AGV, WCS, PTL).
profile CSV    Order lines export (one row per order line). Computes orders,
               lines/order, units/line, units/order, single-line order share and
               SKU velocity (ABC by lines: A=top 80%, B=next 15%, C=rest) to
               ground picking-strategy and slotting advice.

Reads files only; never fetches or runs anything. Python stdlib only.

Usage:
  wms_scan.py scan [PATH] [--json]
  wms_scan.py profile FILE.csv [--order COL] [--sku COL] [--qty COL] [--json]
"""
import argparse, csv, json, os, re, statistics, sys
from collections import Counter, defaultdict

SKIP = {".git", "node_modules", "dist", "build", ".next", "out", "vendor", ".venv", "venv", "__pycache__",
        "coverage", "target", ".dart_tool", "Pods", ".cache"}
EXTS = {".py", ".ts", ".tsx", ".js", ".java", ".kt", ".cs", ".go", ".rb", ".php", ".sql", ".abap", ".json",
        ".yaml", ".yml", ".xml", ".properties", ".scala", ".rs", ".dart", ".swift"}
SIGNALS = {
    "Platform": {"SAP EWM": r"\bEWM\b|/SCWM/", "Manhattan": r"manhattan|\bWMOS\b", "Blue Yonder": r"blue\s*yonder|\bJDA\b",
                 "Korber/HighJump": r"korber|k[oö]rber|highjump", "Infor": r"\binfor\b"},
    "Picking": {"discrete": r"discrete.?pick|single.?order.?pick", "batch": r"batch.?pick", "zone": r"zone.?pick",
                "wave": r"\bwave", "cluster": r"cluster.?pick", "pick-and-pass": r"pick.?and.?pass",
                "goods-to-person": r"goods.?to.?person|\bG2P\b", "pick/put-to-light": r"(pick|put).?to.?light|\bPTL\b",
                "voice": r"voice.?(pick|direct)", "path optimization": r"s.?shape|largest.?gap|pick.?path|route.?optim"},
    "Allocation": {"FIFO": r"\bFIFO\b", "FEFO": r"\bFEFO\b|expir", "LIFO": r"\bLIFO\b", "backorder": r"back.?order",
                   "short pick": r"short.?pick"},
    "Inbound": {"ASN": r"\bASN\b|advance.?ship", "receiving": r"receiv", "putaway": r"put.?away", "cross-dock": r"cross.?dock",
                "QC hold": r"qc.?hold|quality.?hold|inspection", "cartonization": r"cartoniz"},
    "Tracking": {"GS1/SSCC": r"\bGS1\b|\bSSCC\b|GS1-128", "RFID": r"\bRFID\b|\bEPC\b", "LPN": r"\bLPN\b|license.?plate",
                 "lot": r"\blot(_?(no|number|id))?\b|batch.?number", "serial": r"serial.?(no|number)"},
    "Inventory control": {"cycle count": r"cycle.?count", "ABC class": r"\bABC\b|velocity.?class", "adjustment": r"adjust",
                          "reason code": r"reason.?code", "audit trail": r"audit"},
    "Labor": {"labor standard": r"labor.?standard|engineered|\bMOST\b|\bMTM\b", "UPH/productivity": r"per.?hour|\bUPH\b|productivity",
              "interleaving": r"interleav", "task assignment": r"assign.?task|task.?assign"},
    "Integration": {"EDI": r"\bEDI\b|\b(940|943|944|945|856|846)\b", "ERP": r"\bERP\b|\bSAP\b|netsuite|oracle", "TMS": r"\bTMS\b",
                    "OMS": r"\bOMS\b", "queue/stream": r"kafka|rabbitmq|\bsqs\b|pubsub", "carrier": r"fedex|\bups\b|usps|dhl|easypost|shipengine"},
    "Automation": {"AS/RS": r"AS/?RS", "AMR/AGV": r"\bAMR\b|\bAGV\b", "WCS": r"\bWCS\b|warehouse.?control", "conveyor/sorter": r"conveyor|sorter|sortation"},
}


def scan(root):
    comp = {g: {k: re.compile(v, re.I) for k, v in d.items()} for g, d in SIGNALS.items()}
    res = {g: {k: [0, []] for k in d} for g, d in SIGNALS.items()}
    n = 0
    for dp, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in SKIP and not d.startswith(".")]
        for f in fs:
            if os.path.splitext(f)[1].lower() not in EXTS:
                continue
            p = os.path.join(dp, f)
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            n += 1
            rel = os.path.relpath(p, root)
            for g, d in comp.items():
                for k, rx in d.items():
                    c = len(rx.findall(txt))
                    if c:
                        res[g][k][0] += c
                        if len(res[g][k][1]) < 3:
                            res[g][k][1].append(rel)
    return n, res


def profile(path, oc, sc, qc):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    if not rows:
        sys.exit("empty CSV")
    cols = {c.lower(): c for c in rows[0]}
    def pick(want, cands):
        if want:
            return want
        for c in cands:
            if c in cols:
                return cols[c]
        sys.exit(f"cannot find column among {cands}; pass it explicitly")
    oc = pick(oc, ["order_id", "order", "orderid", "order_no", "order_number"])
    sc = pick(sc, ["sku", "item", "item_id", "product", "sku_id"])
    qc = pick(qc, ["qty", "quantity", "units", "qty_ordered"])
    lines, units, sku_lines = Counter(), Counter(), Counter()
    for r in rows:
        try:
            q = float(r[qc] or 0)
        except ValueError:
            q = 0
        lines[r[oc]] += 1; units[r[oc]] += q; sku_lines[r[sc]] += 1
    total = sum(sku_lines.values())
    abc, cum = Counter(), 0
    for sku, c in sku_lines.most_common():
        cls = "A" if cum < 0.8 * total else "B" if cum < 0.95 * total else "C"
        abc[cls] += 1; cum += c
    lpo = list(lines.values())
    return {"orders": len(lines), "lines": total, "skus": len(sku_lines),
            "lines_per_order_avg": round(statistics.mean(lpo), 2), "lines_per_order_median": statistics.median(lpo),
            "units_per_line_avg": round(sum(units.values()) / total, 2),
            "units_per_order_avg": round(sum(units.values()) / len(lines), 2),
            "single_line_order_pct": round(100 * sum(1 for v in lpo if v == 1) / len(lpo), 1),
            "abc_sku_counts": dict(sorted(abc.items())),
            "top_skus_by_lines": sku_lines.most_common(10)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("path", nargs="?", default="."); s.add_argument("--json", action="store_true")
    p = sub.add_parser("profile"); p.add_argument("file"); p.add_argument("--json", action="store_true")
    p.add_argument("--order"); p.add_argument("--sku"); p.add_argument("--qty")
    a = ap.parse_args()
    if a.cmd == "profile":
        r = profile(a.file, a.order, a.sku, a.qty)
        print(json.dumps(r, indent=2) if a.json else "\n".join(f"{k}: {v}" for k, v in r.items()))
        return 0
    n, res = scan(os.path.abspath(a.path))
    if a.json:
        print(json.dumps({"files_scanned": n, "signals": {g: {k: {"hits": v[0], "files": v[1]} for k, v in d.items() if v[0]}
                                                         for g, d in res.items()}}, indent=2))
        return 0
    print(f"{n} files scanned")
    for g, d in res.items():
        found = {k: v for k, v in d.items() if v[0]}
        missing = [k for k, v in d.items() if not v[0]]
        print(f"\n{g}: {len(found)}/{len(d)} present")
        for k, v in sorted(found.items(), key=lambda x: -x[1][0]):
            print(f"  {k:<20} {v[0]:>5}  {', '.join(v[1])}")
        if missing:
            print(f"  not found: {', '.join(missing)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
