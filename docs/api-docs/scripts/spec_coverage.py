#!/usr/bin/env python3
"""Route coverage and lint for the api-docs skill (Phase 5).

1. Extracts routes from source with framework regexes (Express, Fastify,
   Hono, Koa-router, NestJS, FastAPI, Flask, Django path(), Go net/http,
   chi, gin, echo, Spring).
2. Reads an OpenAPI spec (JSON, or YAML; PyYAML is used if installed,
   otherwise a built-in reader for the paths section).
3. Reports routes missing from the spec, spec paths with no route, and
   operations missing operationId / summary or description / responses /
   an error response, plus $refs that point to undefined components.

Python stdlib only, no network.

Usage:
  spec_coverage.py --spec docs/openapi.yaml [--src src] [--prefix /api] [--json]
"""
import argparse
import json
import os
import re
import sys

METHODS = ("get", "post", "put", "patch", "delete", "head", "options")
SRC_EXTS = {".js", ".ts", ".mjs", ".cjs", ".py", ".go", ".java", ".kt", ".rb"}
SKIP = {"node_modules", ".git", "dist", "build", "vendor", ".venv", "venv", "__pycache__", "target", "coverage"}
TEST_RE = re.compile(r"(\.test\.|\.spec\.|_test\.go$|/tests?/|/__tests__/)")

M = "|".join(METHODS)
PATTERNS = [
    # express/fastify/hono/koa: app.get('/x'), router.post("/x"), fastify.delete(`/x`)
    re.compile(rf"\b\w+\.({M})\s*\(\s*['\"`](/[^'\"`]*)['\"`]", re.I),
    # fastify.route({ method: 'GET', url: '/x' })
    re.compile(r"method\s*:\s*['\"](\w+)['\"][^}]{0,200}?url\s*:\s*['\"](/[^'\"]*)['\"]", re.S),
    # FastAPI / Flask-style decorators: @app.get("/x"), @router.post('/x')
    re.compile(rf"@\w+\.({M})\(\s*['\"](/[^'\"]*)['\"]", re.I),
    # gin/echo/chi: r.GET("/x"), e.POST("/x"), r.Get("/x")
    re.compile(r"\b\w+\.(GET|POST|PUT|PATCH|DELETE|Get|Post|Put|Patch|Delete)\(\s*\"(/[^\"]*)\""),
    # Go 1.22 net/http: HandleFunc("GET /x", ...)
    re.compile(r"Handle(?:Func)?\(\s*\"(GET|POST|PUT|PATCH|DELETE) (/[^\"]*)\""),
    # Spring: @GetMapping("/x")
    re.compile(r"@(Get|Post|Put|Patch|Delete)Mapping\(\s*(?:value\s*=\s*|path\s*=\s*)?\"(/[^\"]*)\""),
]
FLASK_RE = re.compile(r"@\w+\.route\(\s*['\"](/[^'\"]*)['\"](?:[^)]*methods\s*=\s*\[([^\]]*)\])?")
NEST_CTRL_RE = re.compile(r"@Controller\(\s*['\"]?([^'\")]*)['\"]?\s*\)")
NEST_METHOD_RE = re.compile(r"@(Get|Post|Put|Patch|Delete)\(\s*(?:['\"]([^'\"]*)['\"])?\s*\)")
DJANGO_RE = re.compile(r"\b(?:re_)?path\(\s*r?['\"]([^'\"]*)['\"]")


def norm(path, prefix=""):
    p = path.split("?")[0]
    p = re.sub(r"<(?:\w+:)?(\w+)>", r"{\1}", p)       # flask/django <int:id>
    p = re.sub(r":(\w+)\??", r"{\1}", p)                # express :id
    p = re.sub(r"\{(\w+):[^}]*\}", r"{\1}", p)          # chi {id:[0-9]+}
    p = re.sub(r"\*$", "{wildcard}", p)
    if prefix and not p.startswith(prefix):
        p = prefix.rstrip("/") + "/" + p.lstrip("/")
    p = "/" + p.strip("/")
    return re.sub(r"\{[^}]+\}", "{}", p), p


def extract_routes(src, prefix):
    routes = {}
    for d, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        for f in files:
            full = os.path.join(d, f)
            if os.path.splitext(f)[1] not in SRC_EXTS or TEST_RE.search(full.replace(os.sep, "/")):
                continue
            text = open(full, encoding="utf-8", errors="replace").read()

            def add(method, path, pos):
                key, shown = norm(path, prefix)
                line = text.count("\n", 0, pos) + 1
                routes.setdefault((method.upper(), key), {"method": method.upper(), "path": shown, "where": f"{full}:{line}"})

            for rx in PATTERNS:
                for m in rx.finditer(text):
                    add(m.group(1), m.group(2), m.start())
            for m in FLASK_RE.finditer(text):
                methods = re.findall(r"\w+", m.group(2) or "GET")
                for meth in methods:
                    add(meth, m.group(1), m.start())
            ctrl = NEST_CTRL_RE.search(text)
            if ctrl:
                base = "/" + ctrl.group(1).strip("/")
                for m in NEST_METHOD_RE.finditer(text):
                    add(m.group(1), base + ("/" + m.group(2).strip("/") if m.group(2) else ""), m.start())
            if f == "urls.py":
                for m in DJANGO_RE.finditer(text):
                    add("ANY", "/" + m.group(1).lstrip("^").rstrip("$"), m.start())
    return routes


def read_yaml_paths(text):
    """Minimal reader: enough of the paths section for coverage + lint, no PyYAML needed."""
    spec = {"paths": {}, "components": {"schemas": {}}, "_refs": re.findall(r"\$ref:\s*['\"]?([^'\"\s]+)", text)}
    lines = text.splitlines()
    section, cur_path, cur_op, comp, op_indent = None, None, None, None, None
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        ind = len(raw) - len(raw.lstrip(" "))
        key = raw.strip().split(":", 1)[0].strip("'\"")
        if ind == 0:
            section = key
            continue
        if section == "paths":
            if ind == 2 and key.startswith("/"):
                cur_path, cur_op = key, None
                spec["paths"][cur_path] = {}
            elif ind == 4 and cur_path and key in METHODS:
                cur_op, op_indent = {}, ind
                spec["paths"][cur_path][key] = cur_op
            elif cur_op is not None and ind == op_indent + 2:
                val = raw.split(":", 1)[1].strip() if ":" in raw else ""
                cur_op[key] = val or True
            elif cur_op is not None and ind == op_indent + 4 and "responses" in cur_op and re.fullmatch(r"\d{3}|default|\dXX", key):
                if not isinstance(cur_op["responses"], dict):
                    cur_op["responses"] = {}
                cur_op["responses"][key] = True
        elif section == "components":
            if ind == 2:
                comp = key
                spec["components"].setdefault(comp, {})
            elif ind == 4 and comp:
                spec["components"][comp][key] = True
    return spec


def load_spec(path):
    text = open(path, encoding="utf-8").read()
    if text.lstrip().startswith("{"):
        spec = json.loads(text)
        spec["_refs"] = re.findall(r"\"\$ref\"\s*:\s*\"([^\"]+)\"", text)
        return spec
    try:
        import yaml  # optional
        spec = yaml.safe_load(text)
        spec["_refs"] = re.findall(r"\$ref:\s*['\"]?([^'\"\s]+)", text)
        return spec
    except ImportError:
        return read_yaml_paths(text)


def lint(spec):
    issues = []
    for path, item in (spec.get("paths") or {}).items():
        for method, op in item.items():
            if method not in METHODS or not isinstance(op, dict):
                continue
            loc = f"{method.upper()} {path}"
            if not op.get("operationId"):
                issues.append((loc, "missing operationId"))
            if not op.get("summary") and not op.get("description"):
                issues.append((loc, "missing summary/description"))
            resp = op.get("responses")
            if not resp:
                issues.append((loc, "missing responses"))
            elif isinstance(resp, dict) and not any(str(k).startswith(("4", "5")) or k == "default" for k in resp):
                issues.append((loc, "no error response documented"))
            params = re.findall(r"\{(\w+)\}", path)
            declared = {p.get("name") for p in op.get("parameters", []) if isinstance(p, dict)} | \
                       {p.get("name") for p in item.get("parameters", []) if isinstance(p, dict)}
            if params and (op.get("parameters") or item.get("parameters")) is not None and isinstance(op.get("parameters", []), list):
                missing = [p for p in params if p not in declared and declared]
                if missing:
                    issues.append((loc, "path params not declared: " + ", ".join(missing)))
    comps = spec.get("components") or {}
    for ref in sorted(set(spec.get("_refs", []))):
        m = re.fullmatch(r"#/components/(\w+)/([^/]+)", ref)
        if m and m.group(2) not in (comps.get(m.group(1)) or {}):
            issues.append((ref, "unresolved $ref"))
    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--src", default=".", help="source root to scan for routes")
    ap.add_argument("--prefix", default="", help="global prefix the app mounts routes under, e.g. /api/v1")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    spec = load_spec(args.spec)
    routes = extract_routes(args.src, args.prefix)
    spec_ops = {}
    for path, item in (spec.get("paths") or {}).items():
        for method in item:
            if method in METHODS:
                spec_ops[(method.upper(), norm(path)[0])] = path
    spec_paths = {k[1] for k in spec_ops}
    missing = [r for k, r in sorted(routes.items()) if k not in spec_ops and not (k[0] == "ANY" and k[1] in spec_paths)]
    code_keys = {k for k in routes} | {(m, k[1]) for k in routes if k[0] == "ANY" for m in (x.upper() for x in METHODS)}
    extra = [{"method": m, "path": p} for (m, key), p in sorted(spec_ops.items()) if (m, key) not in code_keys]
    issues = lint(spec)
    report = {"routes_in_code": len(routes), "operations_in_spec": len(spec_ops), "paths_in_spec": len(spec.get("paths") or {}),
              "missing_from_spec": missing, "spec_without_route": extra,
              "lint": [{"where": w, "issue": i} for w, i in issues]}
    if args.json:
        json.dump(report, sys.stdout, indent=2)
        print()
    else:
        print(f"Routes in code: {report['routes_in_code']} | operations in spec: {report['operations_in_spec']} ({report['paths_in_spec']} paths)")
        print(f"\nRoutes missing from spec ({len(missing)}):")
        for r in missing:
            print(f"  {r['method']:6s} {r['path']}   {r['where']}")
        print(f"\nSpec operations with no matching route ({len(extra)}):")
        for r in extra:
            print(f"  {r['method']:6s} {r['path']}")
        print(f"\nLint issues ({len(issues)}):")
        for w, i in issues:
            print(f"  {w}: {i}")
    sys.exit(1 if missing or extra or issues else 0)


if __name__ == "__main__":
    main()
