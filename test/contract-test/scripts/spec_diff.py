#!/usr/bin/env python3
"""OpenAPI quality counter and breaking-change differ for the contract-test skill.

With one spec: inventories every operation (method, path, auth, request body
required fields, response codes) and counts spec-quality gaps: operations
without a description/summary, without any 4xx/5xx response, without an
operationId, and path segments mixing naming styles.

With --base OLD_SPEC: also diffs OLD -> NEW and classifies each change as
BREAKING or safe: removed paths/operations, removed status codes, removed
response fields, changed field types, new required request fields, newly
required query/header parameters. Local $ref pointers (#/components/...) are
resolved. Exits 1 when breaking changes are found.

Reads JSON specs with the stdlib; YAML specs need PyYAML if it is installed
(otherwise convert to JSON first). Offline, no network.

Usage:
  spec_diff.py NEW_SPEC [--base OLD_SPEC] [--json]
"""
import argparse
import json
import re
import sys

METHODS = ("get", "post", "put", "patch", "delete", "head", "options")


def load(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml  # optional
        except ImportError:
            sys.exit(f"{path}: YAML needs PyYAML; convert the spec to JSON first")
        return yaml.safe_load(text)
    return json.loads(text)


def deref(spec, node, depth=0):
    while isinstance(node, dict) and "$ref" in node and depth < 20:
        ref = node["$ref"]
        if not ref.startswith("#/"):
            return node
        cur = spec
        for part in ref[2:].split("/"):
            cur = cur.get(part.replace("~1", "/").replace("~0", "~"), {}) if isinstance(cur, dict) else {}
        node, depth = cur, depth + 1
    return node


def fields(spec, schema, prefix="", out=None, depth=0):
    """Flatten a schema to {dotted.path: type}."""
    out = {} if out is None else out
    schema = deref(spec, schema)
    if not isinstance(schema, dict) or depth > 8:
        return out
    for key in ("allOf",):
        for sub in schema.get(key, []):
            fields(spec, sub, prefix, out, depth + 1)
    t = schema.get("type") or ("object" if "properties" in schema else None)
    if prefix:
        out[prefix] = t if not isinstance(t, list) else "|".join(t)
    for name, sub in (schema.get("properties") or {}).items():
        fields(spec, sub, f"{prefix}.{name}" if prefix else name, out, depth + 1)
    if t == "array" and "items" in schema:
        fields(spec, schema["items"], prefix + "[]", out, depth + 1)
    return out


def required(spec, schema, prefix="", depth=0):
    schema = deref(spec, schema)
    req = set()
    if not isinstance(schema, dict) or depth > 8:
        return req
    for sub in schema.get("allOf", []):
        req |= required(spec, sub, prefix, depth + 1)
    for name in schema.get("required", []) or []:
        req.add(f"{prefix}.{name}" if prefix else name)
    for name, sub in (schema.get("properties") or {}).items():
        req |= required(spec, sub, f"{prefix}.{name}" if prefix else name, depth + 1)
    return req


def body_schema(spec, holder):
    holder = deref(spec, holder or {})
    content = holder.get("content") or {}
    for ct in ("application/json", *content.keys()):
        if ct in content:
            return content[ct].get("schema", {})
    return holder.get("schema", {})  # swagger 2 response


def operations(spec):
    ops = {}
    for path, item in (spec.get("paths") or {}).items():
        item = deref(spec, item)
        shared = item.get("parameters", [])
        for m in METHODS:
            op = item.get(m)
            if not isinstance(op, dict):
                continue
            params = [deref(spec, p) for p in shared + op.get("parameters", [])]
            req_body = deref(spec, op.get("requestBody") or {})
            body_params = [p for p in params if p.get("in") == "body"]  # swagger 2
            rb_schema = body_schema(spec, req_body) if req_body else (body_params[0].get("schema", {}) if body_params else {})
            responses = {str(c): fields(spec, body_schema(spec, r)) for c, r in (op.get("responses") or {}).items()}
            ops[f"{m.upper()} {path}"] = {
                "description": bool(op.get("description") or op.get("summary")),
                "operationId": op.get("operationId"),
                "auth": bool(op.get("security", spec.get("security"))),
                "params_required": sorted(f"{p.get('in')}:{p.get('name')}" for p in params if p.get("required") and p.get("in") != "body"),
                "body_required": sorted(required(spec, rb_schema)),
                "body_fields": fields(spec, rb_schema),
                "responses": responses,
            }
    return ops


def quality(ops):
    q = {"operations": len(ops), "missing_description": [], "missing_error_response": [],
         "missing_operationId": [], "mixed_naming": []}
    styles = set()
    for key, op in ops.items():
        if not op["description"]:
            q["missing_description"].append(key)
        if not any(c[0] in "45" or c == "default" for c in op["responses"]):
            q["missing_error_response"].append(key)
        if not op["operationId"]:
            q["missing_operationId"].append(key)
        for seg in key.split(" ", 1)[1].split("/"):
            if seg and not seg.startswith("{"):
                styles.add("snake" if "_" in seg else "kebab" if "-" in seg else "camel" if re.search(r"[a-z][A-Z]", seg) else "plain")
    named = styles - {"plain"}
    if len(named) > 1:
        q["mixed_naming"] = sorted(named)
    return q


def diff(old, new):
    changes = []
    add = lambda kind, where, detail, breaking: changes.append(
        {"change": kind, "where": where, "detail": detail, "breaking": breaking})
    for key in sorted(set(old) - set(new)):
        add("operation removed", key, "", True)
    for key in sorted(set(new) - set(old)):
        add("operation added", key, "", False)
    for key in sorted(set(old) & set(new)):
        o, n = old[key], new[key]
        for c in sorted(set(o["responses"]) - set(n["responses"])):
            add("status code removed", key, c, True)
        for c in sorted(set(n["responses"]) - set(o["responses"])):
            add("status code added", key, c, c.startswith("2"))
        for c in sorted(set(o["responses"]) & set(n["responses"])):
            of, nf = o["responses"][c], n["responses"][c]
            for f in sorted(set(of) - set(nf)):
                add("response field removed", key, f"{c} {f}", True)
            for f in sorted(set(of) & set(nf)):
                if of[f] and nf[f] and of[f] != nf[f]:
                    add("response field type changed", key, f"{c} {f}: {of[f]} -> {nf[f]}", True)
            for f in sorted(set(nf) - set(of)):
                add("response field added", key, f"{c} {f}", False)
        for f in sorted(set(n["body_required"]) - set(o["body_required"])):
            add("required request field added", key, f, True)
        for f in sorted(set(o["body_fields"]) & set(n["body_fields"])):
            if o["body_fields"][f] and n["body_fields"][f] and o["body_fields"][f] != n["body_fields"][f]:
                add("request field type changed", key, f"{f}: {o['body_fields'][f]} -> {n['body_fields'][f]}", True)
        for p in sorted(set(n["params_required"]) - set(o["params_required"])):
            add("required parameter added", key, p, True)
        if n["auth"] and not o["auth"]:
            add("auth now required", key, "", True)
    return changes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("--base", help="previous version of the spec")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    new_spec = load(a.spec)
    new = operations(new_spec)
    result = {"quality": quality(new), "inventory": {k: {"auth": v["auth"], "responses": sorted(v["responses"])} for k, v in new.items()}}
    if a.base:
        result["changes"] = diff(operations(load(a.base)), new)
    if a.json:
        print(json.dumps(result, indent=2))
    else:
        q = result["quality"]
        print(f"Operations: {q['operations']}")
        for k, v in result["inventory"].items():
            print(f"  {k:40} auth={'yes' if v['auth'] else 'no '} responses={','.join(v['responses'])}")
        labels = {"missing_description": "Missing descriptions", "missing_error_response": "Missing error responses",
                  "missing_operationId": "Missing operationId"}
        for label, title in labels.items():
            print(f"{title}: {len(q[label])}" + (f"  ({', '.join(q[label])})" if q[label] else ""))
        if q["mixed_naming"]:
            print("Inconsistent path naming: " + ", ".join(q["mixed_naming"]))
        if a.base:
            br = [c for c in result["changes"] if c["breaking"]]
            print(f"\nChanges vs base: {len(result['changes'])} ({len(br)} breaking)")
            for c in result["changes"]:
                print(f"  {'BREAKING' if c['breaking'] else 'safe    '}  {c['change']:30} {c['where']}  {c['detail']}")
    sys.exit(1 if a.base and any(c["breaking"] for c in result["changes"]) else 0)


if __name__ == "__main__":
    main()
