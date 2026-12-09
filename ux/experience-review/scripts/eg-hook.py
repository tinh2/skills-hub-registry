#!/usr/bin/env python3
"""Experience Guardian hooks for Claude Code (python 3.9, stdlib only).

  eg-hook.py post-edit   PostToolUse Write|Edit|MultiEdit: lint the NEW ui code only,
                         feed findings back as additionalContext, count ui churn.
  eg-hook.py post-bash   PostToolUse Bash: the same lint for UI files a shell command wrote
                         (sed -i, heredocs, codemods), on lines not reported yet.
  eg-hook.py post-agent  PostToolUse Agent|Task|Skill: an experience review ran, reset churn.
  eg-hook.py stop        Stop: block once if touched files still have lint findings, and
                         once per batch of ui churn to ask for an experience-guardian review
                         (or a one-line skip reason).

Repos with .experience-guardian.json also get a digest of their UI standard (rule ids,
titles, newest Changelog lines, gates) once per agent, built live from the standard.

Never fails loudly: any error exits 0 with no output, so a bug here can't break a session.
Opt out: EG_OFF=1, or a file named .experience-guardian.off at the repo root.
Tune: EG_MIN_LINES (default 30), EG_MIN_FILES (default 3), EG_HEADLESS=1 to nudge in -p runs.
State and log live in EG_HOME (default ~/.claude/experience-guardian).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
BASE = os.environ.get("EG_HOME") or os.path.join(HOME, ".claude", "experience-guardian")
STATE_DIR = os.path.join(BASE, "state")
LOG = os.path.join(BASE, "hook.log")

UI_EXT = {".tsx", ".jsx", ".vue", ".svelte", ".astro", ".css", ".scss", ".sass", ".less",
          ".html", ".dart", ".swift"}
SKIP_PARTS = ("/node_modules/", "/dist/", "/build/", "/.next/", "/out/", "/coverage/",
              "/test/", "/tests/", "/__tests__/", "/e2e/", "/.dart_tool/", "/Pods/",
              "/.claude/", "/agent-memory/", "/vendor/", "/generated/")
SKIP_SUFFIX = (".test.tsx", ".test.jsx", ".spec.tsx", ".spec.jsx", ".stories.tsx",
               ".stories.jsx", ".g.dart", ".freezed.dart", "_test.dart", ".min.css")
TOKEN_FILE = re.compile(r"(token|theme|palette|colou?rs?|variables|kit|design[-_]system)",
                        re.I)


def log(msg):
    try:
        with open(LOG, "a") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


def is_ui_file(path):
    if not path:
        return False
    p = path.replace("\\", "/")
    ext = os.path.splitext(p)[1].lower()
    if ext not in UI_EXT:
        return False
    # Claude Code puts worktrees under <repo>/.claude/worktrees/: that is product code, not
    # Claude config, so take the segment out before the /.claude/ skip.
    pp = re.sub(r"/\.claude/worktrees/[^/]+/", "/", p)
    if any(s in pp for s in SKIP_PARTS) or p.endswith(SKIP_SUFFIX):
        return False
    if ext == ".dart" and "/lib/" not in p:
        return False
    if ext == ".swift":
        try:
            with open(p, errors="replace") as f:
                return "SwiftUI" in f.read(4000)
        except Exception:
            return False
    return True


def repo_root(path):
    d = os.path.dirname(os.path.abspath(path))
    while d and d != "/":
        if os.path.exists(os.path.join(d, ".git")):
            return d
        d = os.path.dirname(d)
    return None


def opted_out(path_or_dir):
    if os.environ.get("EG_OFF") == "1":
        return True
    root = repo_root(os.path.join(path_or_dir, "x")) if os.path.isdir(path_or_dir) \
        else repo_root(path_or_dir)
    return bool(root and os.path.exists(os.path.join(root, ".experience-guardian.off")))


# ---------------------------------------------------------------- state

def state_path(sid):
    safe = re.sub(r"[^A-Za-z0-9_-]", "", sid or "nosession")[:80]
    return os.path.join(STATE_DIR, safe + ".json")


def load_state(sid):
    try:
        with open(state_path(sid)) as f:
            return json.load(f)
    except Exception:
        return {"files": {}, "lines": 0, "reviews": 0, "nudges": 0}


def save_state(sid, st):
    os.makedirs(STATE_DIR, exist_ok=True)
    tmp = state_path(sid) + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
    os.replace(tmp, state_path(sid))


def prune_old_state():
    try:
        cutoff = time.time() - 7 * 86400
        for n in os.listdir(STATE_DIR):
            p = os.path.join(STATE_DIR, n)
            if os.path.getmtime(p) < cutoff:
                os.remove(p)
    except Exception:
        pass


# ---------------------------------------------------------------- lint

HEX = re.compile(r"(?<![\w&/-])#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
FUNC_COLOR = re.compile(r"\b(?:rgba?|hsla?|oklch|oklab)\(\s*\d[^)]{0,40}\)")
DART_COLOR = re.compile(r"\bColor\(0x[0-9a-fA-F]{6,8}\)|\bColors\.(?!transparent\b)[a-z]\w*")
SWIFT_COLOR = re.compile(r"\b(?:UI)?Color\(\s*red:|\.foregroundColor\(\.(?:red|blue|green|"
                         r"black|white|gray|orange|yellow|purple|pink)\)")
CSS_COMMENT = re.compile(r"/\*.*?\*/", re.S)
LINE_COMMENT = re.compile(r"(^|\s)//.*$", re.M)


def _strip_comments(text):
    return LINE_COMMENT.sub(" ", CSS_COMMENT.sub(" ", text))


def project_has(root, needle, cache):
    """Cheap repo-wide check (git grep) so per-file rules don't nag about global handling."""
    key = "%s::%s" % (root, needle)
    if key in cache:
        return cache[key]
    found = False
    if root:
        try:
            r = subprocess.run(["git", "-C", root, "grep", "-q", "-I", "-F", needle, "--",
                                "*.css", "*.scss", "*.tsx", "*.jsx", "*.ts", "*.js",
                                "*.dart", "*.vue", "*.svelte", "*.html"],
                               capture_output=True, timeout=3)
            found = r.returncode == 0
        except Exception:
            found = True  # unknown: don't nag
    cache[key] = found
    return found


def lint(path, new_text, full_text, cache):
    """Return findings about NEW text only. Each rule is precise on purpose: a noisy hook
    trains everyone to ignore it."""
    out = []
    ext = os.path.splitext(path)[1].lower()
    base = os.path.basename(path)
    code = _strip_comments(new_text)
    is_css = ext in (".css", ".scss", ".sass", ".less")
    is_markup = ext in (".tsx", ".jsx", ".vue", ".svelte", ".astro", ".html")
    is_web = is_css or is_markup
    root = repo_root(path)

    # 1. hardcoded colors outside token/theme files
    if not TOKEN_FILE.search(base):
        hits = []
        if is_web:
            for ln in code.splitlines():
                s = ln.strip()
                if s.startswith("--"):  # defining a custom property is token work
                    continue
                if re.search(r"shadow\s*:|drop-shadow\(", s) and not HEX.search(s) and \
                        not re.search(r"rgba?\(\s*(?!0[\s,]|255[\s,])\d", s):
                    continue  # neutral black/white shadows are fine
                if re.search(r"\b(?:href|src|url|id|key|to)=|url\(|&#", s):
                    continue
                if is_css:
                    if ":" in s:
                        hits += HEX.findall(s.split(":", 1)[1])
                else:  # markup: only in a string literal or a style value, not "PR #415"
                    hits += [h.lstrip("'\"` :") for h in re.findall(
                        r"(?:['\"`]\s*|:\s*)#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|"
                        r"[0-9a-fA-F]{3,4})\b", s)]
                hits += FUNC_COLOR.findall(s)
        elif ext == ".dart":
            hits = DART_COLOR.findall(code)
        elif ext == ".swift":
            hits = SWIFT_COLOR.findall(code)
        if hits:
            uniq = sorted(set(hits))[:4]
            out.append("hardcoded color %s: use the theme tokens so light/dark and the "
                       "palette stay consistent" % ", ".join(uniq))

    if is_web:
        # 2. focus ring removed
        if re.search(r"outline\s*:\s*(?:none|0)\b", code) and "focus-visible" not in full_text:
            out.append("`outline: none` with no :focus-visible replacement in this file: "
                       "keyboard users lose the focus ring")
        # 3. transition: all
        if re.search(r"transition(?:-property)?\s*:\s*all\b", code):
            out.append("`transition: all` animates layout properties and causes jank: "
                       "list the properties (transform, opacity, color)")
        # 4. slow UI motion (excluding infinite loaders)
        # animation-duration alone is skipped: its iteration-count may say infinite elsewhere
        for m in re.finditer(r"(?<![-\w])(transition(?:-duration)?|animation)\s*:[^;{}\n]*",
                             code):
            decl = m.group(0)
            if "infinite" in decl:
                continue
            for v, unit in re.findall(r"(\d*\.?\d+)(ms|s)\b", decl):
                ms = float(v) * (1000 if unit == "s" else 1)
                if ms > 600:
                    out.append("%s of %dms: UI responses feel sluggish past ~400ms "
                               "(120-300ms typical)" % (m.group(1).split("-")[0], ms))
                    break
        # 5. motion without reduced-motion handling
        adds_motion = re.search(r"@keyframes|animation\s*:|<motion\.|animate=\{|"
                                r"\.animate\(", code)
        if adds_motion and "prefers-reduced-motion" not in full_text and \
                "useReducedMotion" not in full_text and \
                not project_has(root, "prefers-reduced-motion", cache):
            out.append("adds animation but the project has no prefers-reduced-motion "
                       "handling: respect reduced motion")
        # 6. tiny type
        for v in re.findall(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", code):
            if float(v) < 12:
                out.append("font-size %spx is below readable size (12px min, 14-16px body)"
                           % v)
                break
        # 7. fixed wide widths
        for v in re.findall(r"(?<![-\w])width\s*:\s*(\d{3,})px", code):
            if int(v) >= 480:
                out.append("fixed width %spx will overflow a 390px phone: use max-width / "
                           "min() / fluid layout" % v)
                break
        # 8. zoom disabled
        if re.search(r"user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b", code):
            out.append("viewport disables zoom: an accessibility failure, remove "
                       "user-scalable=no / maximum-scale=1")

    if is_markup:
        # 9. images without alt
        for tag in re.findall(r"<img\b[^>]*>", new_text, re.S):
            if not re.search(r"\balt\s*=", tag):
                out.append("<img> without alt: add alt text (or alt=\"\" if decorative)")
                break
        # 10. click handlers on non-interactive elements
        for tag in re.findall(r"<(?:div|span|li|td|section|article)\b[^>]*\bonClick\s*=[^>]*>",
                              new_text, re.S):
            if not re.search(r"\brole\s*=", tag) or not re.search(r"onKey(?:Down|Up)|tabIndex",
                                                                  tag):
                out.append("onClick on a non-interactive element: use <button> (keyboard, "
                           "focus and screen readers come free)")
                break
        # 11. native dialogs
        if re.search(r"(?<![\w.])(?:window\.)?(?:alert|confirm|prompt)\(\s*['\"`]", code):
            out.append("native alert/confirm/prompt: use the app's dialog or an undo toast")
        # 12. placeholder / debug copy
        if re.search(r"[Ll]orem ipsum|>\s*TODO\b|>\s*\{\s*JSON\.stringify\([^)]*\)\s*\}\s*</(?!pre)",
                     new_text):
            out.append("placeholder or debug content in rendered markup")

    if ext == ".dart":
        if re.search(r"\b(?:GestureDetector|InkWell)\(", code) and \
                "Semantics" not in full_text:
            out.append("tappable GestureDetector/InkWell with no Semantics in this file: "
                       "wrap it so screen readers can reach it")
        if re.search(r"AnimationController\(", code) and \
                not project_has(root, "disableAnimations", cache):
            out.append("adds an AnimationController but the project never checks "
                       "MediaQuery.disableAnimations: respect reduced motion")

    # dedupe, keep order, cap
    seen, res = set(), []
    for o in out:
        if o not in seen:
            seen.add(o)
            res.append(o)
    return res[:6]


# ---------------------------------------------------------------- repo standard

def repo_config(root):
    """A repo may carry .experience-guardian.json: its UI standard and extra lint rules.
    {"standard": "path.md", "paths": [...], "exclude": [...], "cssHoverMedia": bool,
     "rules": [{"id", "pattern", "message", "ext": [...]}]}"""
    if not root:
        return None
    try:
        with open(os.path.join(root, ".experience-guardian.json")) as f:
            cfg = json.load(f)
        return cfg if isinstance(cfg, dict) else None
    except Exception:
        return None


def _in_scope(path, root, cfg):
    rel = os.path.relpath(path, root).replace("\\", "/")
    paths = cfg.get("paths") or [""]
    if not any(rel.startswith(p) for p in paths):
        return False
    return not any(x in rel for x in cfg.get("exclude") or [])


def _top_level_hover(full_css):
    """Selectors with :hover that are not inside an @media (hover: hover) block."""
    out, stack, buf = [], [], ""
    text = CSS_COMMENT.sub(" ", full_css)
    for ch in text:
        if ch == "{":
            head = buf.strip()
            stack.append(head)
            if ":hover" in head and not head.startswith("@") and \
                    not any(re.search(r"hover\s*:\s*hover", h) for h in stack[:-1]):
                out.append(head.split("\n")[-1][:80])
            buf = ""
        elif ch == "}":
            if stack:
                stack.pop()
            buf = ""
        elif ch == ";":
            buf = ""
        else:
            buf += ch
    return out


IGNORE_RX = re.compile(r"(?://|/\*)\s*ui-audit-ignore\b:?(.*)")  # in a code comment only
COMMENT_LINE = re.compile(r"^\s*(//|\*|/\*)")


def parse_ignore(line):
    """`ui-audit-ignore: V5 M2 reason` -> (["V5", "M2"], "reason"); same grammar as the
    repo audit (apps/web/scripts/ui-audit-lib.mjs in skills-hub)."""
    m = IGNORE_RX.search(line or "")
    if not m:
        return None
    rest = re.sub(r"\*/.*$", "", m.group(1)).strip()
    ids = []
    while True:
        mm = re.match(r"([A-Z]\d{1,2})\b[:,]?\s*", rest)
        if not mm:
            break
        ids.append(mm.group(1))
        rest = rest[mm.end():]
    return ids, rest.strip(" -:,")


def _suppressed(lines, i, rid, wild):
    """An ignore on the line or the one above exempts the ids it names (or all, for a
    wildcard id such as skills-hub's A1 partner units)."""
    for ln in (lines[i], lines[i - 1] if i > 0 else ""):
        g = parse_ignore(ln)
        if g and any(x == rid or x in wild for x in g[0]):
            return True
    return False


def repo_lint(path, new_text, full_text, only=None):
    """Findings from the repo's own rules; each cites the rule id of its standard.
    With `only` (1-based line numbers of full_text) it checks those lines in their real
    context, so an ignore comment on an unchanged line above still counts."""
    root = repo_root(path)
    cfg = repo_config(root)
    if not cfg or not _in_scope(path, root, cfg):
        return [], None
    ext = os.path.splitext(path)[1].lower()
    wild = set(cfg.get("wildcardIgnoreIds") or [])
    if only is not None:
        lines = full_text.splitlines()
        idx = [i for i in range(len(lines)) if i + 1 in only]
    else:
        lines = new_text.splitlines()
        idx = list(range(len(lines)))
    out = []
    for r in cfg.get("rules") or []:
        exts = r.get("ext")
        if exts and ext not in exts:
            continue
        rel = os.path.relpath(path, root).replace("\\", "/")
        if any(a in rel for a in r.get("allow") or []):
            continue
        try:
            rx = re.compile(r["pattern"])
            line_rx = re.compile(r["unlessLine"]) if r.get("unlessLine") else None
            near_rx = re.compile(r["unlessNear"]) if r.get("unlessNear") else None
        except Exception as e:
            log("bad rule %s in %s: %r" % (r.get("id"), root, e))
            continue
        for i in idx:
            ln = lines[i]
            if COMMENT_LINE.match(ln):
                continue
            m = rx.search(ln)
            if not m:
                continue
            if line_rx and line_rx.search(ln):
                continue
            if near_rx and near_rx.search("\n".join(lines[max(0, i - 5):i + 6])):
                continue
            if _suppressed(lines, i, r.get("id"), wild):
                continue
            out.append("[%s] %s (`%s`)" % (r.get("id", "?"), r.get("message", ""),
                                           m.group(0)[:40]))
            break
    if cfg.get("cssHoverMedia") and ext in (".css", ".scss") and ":hover" in new_text:
        flines = full_text.splitlines()
        new_heads = [h for h in _top_level_hover(full_text) if h in new_text and not any(
            h in ln and _suppressed(flines, i, "I3", wild) for i, ln in enumerate(flines))]
        if new_heads:
            out.append("[I3] :hover outside @media (hover: hover): %s. Touch screens keep "
                       "the hover state after a tap" % ", ".join(new_heads[:2]))
    return out, cfg.get("standard")


def new_text_of(tool, ti):
    if tool == "Write":
        return ti.get("content") or ""
    if tool == "Edit":
        return ti.get("new_string") or ""
    if tool == "MultiEdit":
        return "\n".join(e.get("new_string") or "" for e in ti.get("edits") or [])
    return ""


def changed_lines(tool, ti):
    if tool == "Write":
        return min(len((ti.get("content") or "").splitlines()), 200)
    if tool == "Edit":
        a = len((ti.get("old_string") or "").splitlines())
        b = len((ti.get("new_string") or "").splitlines())
        return max(a, b, 1)
    if tool == "MultiEdit":
        n = 0
        for e in ti.get("edits") or []:
            n += max(len((e.get("old_string") or "").splitlines()),
                     len((e.get("new_string") or "").splitlines()), 1)
        return n
    return 0


# ---------------------------------------------------------------- standard digest

RULE_TITLE = re.compile(r"\*\*([A-Z]\d{1,2}) ([^*]+?)\.?\*\*")


def standard_digest(root, cfg):
    """A compact, always-current summary of the repo standard: every rule id with its
    title, the newest Changelog lines and the gates. Built from the files on each call,
    so it follows the standard as it evolves. A low-effort agent won't open a long
    document; this puts the rule list in its context."""
    try:
        with open(os.path.join(root, cfg["standard"]), errors="replace") as f:
            md = f.read()
    except Exception:
        return ""
    groups, order = {}, []
    for rid, title in RULE_TITLE.findall(md):
        k = rid[0]
        if k not in groups:
            groups[k] = []
            order.append(k)
        groups[k].append("%s %s" % (rid, title.strip()))
    out = ["Rules (ids the checks cite):"] + ["  " + " · ".join(groups[k]) for k in order]
    log_part = md.split("## Changelog", 1)
    if len(log_part) == 2:
        entries = [ln.strip() for ln in log_part[1].splitlines() if ln.startswith("- ")][:3]
        if entries:
            out.append("Latest changes to the standard (newest first):")
            out += ["  " + (e if len(e) <= 320 else e[:317] + "...") for e in entries]
    if cfg.get("gates"):
        out.append("Gates: %s." % cfg["gates"].rstrip("."))
    return "\n".join(out)


def standard_intro(st, root, cfg, agent):
    """Once per repo per agent (a subagent has its own context, so it gets its own)."""
    if not (cfg and cfg.get("standard") and root):
        return ""
    key = "%s::%s" % (root, agent or "main")
    seen = st.setdefault("standards", [])
    if key in seen:
        return ""
    seen.append(key)
    digest = standard_digest(root, cfg)
    return ("This repo has a UI/UX standard every UI change must follow: %s. Read the full "
            "text of any rule you're working near.\n%s\n" % (os.path.join(root, cfg["standard"]),
                                                             digest))


# ---------------------------------------------------------------- churn and seen lines

def _h(line):
    return hashlib.md5(line.strip().encode("utf-8", "replace")).hexdigest()[:12]


def mark_seen(st, path, lines):
    seen = st.setdefault("seen", {}).setdefault(path, [])
    have = set(seen)
    for ln in lines:
        k = _h(ln)
        if ln.strip() and k not in have:
            seen.append(k)
            have.add(k)
    del seen[:-2000]


def count_churn(st, path, n):
    st.setdefault("files", {})
    st["files"][path] = st["files"].get(path, 0) + n
    st["lines"] = st.get("lines", 0) + n
    st.setdefault("touched", {})[path] = time.time()


def added_lines(root, rel, untracked=False):
    """1-based line numbers of `rel` that differ from HEAD (all lines if untracked)."""
    if untracked:
        try:
            with open(os.path.join(root, rel), errors="replace") as f:
                return set(range(1, len(f.read().splitlines()) + 1))
        except Exception:
            return set()
    try:
        r = subprocess.run(["git", "-C", root, "diff", "-U0", "--no-color", "HEAD", "--", rel],
                           capture_output=True, text=True, timeout=3)
    except Exception:
        return set()
    out = set()
    for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", r.stdout, re.M):
        start, n = int(m.group(1)), int(m.group(2) or 1) if m.group(2) != "0" else 0
        out.update(range(start, start + n))
    return out


def lint_lines(path, full, only):
    """Generic + repo findings for the given 1-based lines of a file, in context."""
    lines = full.splitlines()
    new = "\n".join(lines[i - 1] for i in sorted(only) if 0 < i <= len(lines))
    if not new.strip():
        return [], None
    found = lint(path, new, full, {})
    extra, standard = repo_lint(path, new, full, only)
    return (found + [e for e in extra if e not in found])[:8], standard


# ---------------------------------------------------------------- handlers

def post_edit(data):
    tool = data.get("tool_name") or ""
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or (data.get("tool_response") or {}).get("filePath") or ""
    if not is_ui_file(path) or opted_out(path):
        return None
    sid = data.get("session_id") or ""
    st = load_state(sid)
    count_churn(st, path, changed_lines(tool, ti))
    st["cwd"] = data.get("cwd") or st.get("cwd")

    new = new_text_of(tool, ti)
    mark_seen(st, path, new.splitlines())
    try:
        with open(path, errors="replace") as f:
            full = f.read()
    except Exception:
        full = new
    findings = lint(path, new, full, {})
    extra, standard = repo_lint(path, new, full)
    findings = (findings + [e for e in extra if e not in findings])[:8]
    root = repo_root(path)
    intro = standard_intro(st, root, repo_config(root), data.get("agent_id"))
    save_state(sid, st)
    if not findings:
        return {"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                       "additionalContext": intro.strip()}} if intro else None
    log("lint %s: %d finding(s)" % (path, len(findings)))
    ref = (" Rule ids refer to %s." % standard) if standard else ""
    msg = (intro + "Experience lint for %s (new code only; fix now if it applies, ignore if "
           "it's a deliberate exception).%s\n- %s" % (path, ref, "\n- ".join(findings)))
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}}


UI_GLOBS = ["*" + e for e in sorted(UI_EXT)]


def post_bash(data):
    """UI files a shell command wrote (sed -i, heredocs, scripts, codemods): the same lint
    as post-edit, on lines that differ from HEAD and haven't been reported yet."""
    cwd = data.get("cwd") or ""
    root = repo_root(os.path.join(cwd, "x")) if cwd else None
    if not root or opted_out(root):
        return None
    sid = data.get("session_id") or ""
    st = load_state(sid)
    now = time.time()
    since = max(st.get("bash_check", 0), now - 600) - 2
    st["bash_check"] = now
    try:
        r = subprocess.run(["git", "-C", root, "status", "--porcelain", "-z",
                            "--untracked-files=all", "--"] + UI_GLOBS,
                           capture_output=True, text=True, timeout=3)
    except Exception:
        save_state(sid, st)
        return None
    changed = []
    for e in r.stdout.split("\0"):
        if len(e) < 4 or "D" in e[:2]:
            continue
        rel = e[3:]
        p = os.path.join(root, rel)
        try:
            if os.path.getmtime(p) < since:
                continue
        except Exception:
            continue
        if is_ui_file(p):
            changed.append((p, rel, e[:2] == "??"))
    if not changed:
        save_state(sid, st)
        return None
    sections, intro, standard = [], "", None
    for p, rel, untracked in changed[:10]:
        try:
            with open(p, errors="replace") as f:
                full = f.read()
        except Exception:
            continue
        lines = full.splitlines()
        seen = set(st.get("seen", {}).get(p, []))
        only = {i for i in added_lines(root, rel, untracked)
                if 0 < i <= len(lines) and lines[i - 1].strip() and _h(lines[i - 1]) not in seen}
        if not only:
            continue
        count_churn(st, p, len(only))
        mark_seen(st, p, [lines[i - 1] for i in only])
        if not intro:
            intro = standard_intro(st, root, repo_config(root), data.get("agent_id"))
        found, std = lint_lines(p, full, only)
        standard = standard or std
        if found:
            sections.append("%s\n- %s" % (rel, "\n- ".join(found)))
    st["cwd"] = cwd or st.get("cwd")
    save_state(sid, st)
    if not sections and not intro:
        return None
    msg = intro
    if sections:
        log("bash lint %s: %d file(s)" % (root, len(sections)))
        ref = (" Rule ids refer to %s." % standard) if standard else ""
        msg += ("Experience lint for UI files that command changed (new lines only; fix now if "
                "it applies, ignore if it's a deliberate exception).%s\n%s"
                % (ref, "\n".join(sections)))
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg.strip()}}


def post_agent(data):
    ti = data.get("tool_input") or {}
    tool = data.get("tool_name") or ""
    sid = data.get("session_id") or ""
    hit = False
    if tool in ("Agent", "Task") and ti.get("subagent_type") == "experience-guardian":
        hit = True
        # remember the agent id, so resuming it with SendMessage counts as a re-review
        m = re.search(r"agentId:\s*([A-Za-z0-9_-]+)", json.dumps(data.get("tool_response") or ""))
        if m:
            st0 = load_state(sid)
            st0.setdefault("guardians", []).append(m.group(1))
            save_state(sid, st0)
    if tool == "Skill" and (ti.get("skill") or "").endswith("experience-review"):
        hit = True
    if tool == "SendMessage" and (ti.get("to") or "").split(" ")[0] in (
            load_state(sid).get("guardians") or []):
        hit = True
    if not hit:
        return None
    st = load_state(sid)
    st.update(files={}, lines=0, reviews=st.get("reviews", 0) + 1)
    save_state(sid, st)
    log("review recorded for session %s" % sid[:8])
    return None


def unresolved(st):
    """Findings still present in the uncommitted lines of files this session touched.
    The edit-time lint is advisory and easy to scroll past; this is the second look."""
    out = []
    touched = sorted(st.get("touched") or {}, key=lambda p: -st["touched"][p])[:15]
    for p in touched:
        if not os.path.exists(p) or not is_ui_file(p) or opted_out(p):
            continue
        root = repo_root(p)
        if not root:
            continue
        rel = os.path.relpath(p, root)
        try:
            tracked = subprocess.run(["git", "-C", root, "ls-files", "--error-unmatch", "--", rel],
                                     capture_output=True, timeout=3).returncode == 0
            with open(p, errors="replace") as f:
                full = f.read()
        except Exception:
            continue
        found, _ = lint_lines(p, full, added_lines(root, rel, untracked=not tracked))
        out += ["%s: %s" % (rel, x) for x in found]
    return out


def stop(data):
    if data.get("stop_hook_active"):
        return None
    ep = os.environ.get("CLAUDE_CODE_ENTRYPOINT", "cli")
    if ep.startswith("sdk") and os.environ.get("EG_HEADLESS") != "1":
        return None
    sid = data.get("session_id") or ""
    st = load_state(sid)
    cwd = st.get("cwd") or data.get("cwd") or os.getcwd()
    if opted_out(cwd):
        return None
    parts = []

    # 1. lint findings the agent left in place: block once per distinct set
    problems = unresolved(st)
    key = _h("\n".join(problems)) if problems else ""
    if problems and key not in st.get("stop_reported", []):
        st.setdefault("stop_reported", []).append(key)
        del st["stop_reported"][:-50]
        cfg = repo_config(repo_root(os.path.join(cwd, "x")))
        cited = any(re.search(r": \[[A-Z]\d{1,2}\]", x) for x in problems)
        gate = (" The repo's pre-commit hook will block the commit on the [rule id] ones until "
                "they're fixed or marked." if cfg and cfg.get("gates") and cited else "")
        parts.append(
            "UI standard: lines you changed this session still break it:\n- %s\nFix them now, "
            "or mark a deliberate exception on the line above with `ui-audit-ignore: <rule id> "
            "<reason>` (repos with a standard) or say in one line why it's deliberate.%s"
            % ("\n- ".join(problems[:8]), gate))
        log("stop: %d unresolved finding(s) session %s" % (len(problems), sid[:8]))

    # 2. enough UI churn since the last experience review: nudge once per batch
    files = st.get("files") or {}
    min_lines = int(os.environ.get("EG_MIN_LINES", "30"))
    min_files = int(os.environ.get("EG_MIN_FILES", "3"))
    lines = st.get("lines", 0)
    if files and (lines >= min_lines or len(files) >= min_files):
        names = sorted(files, key=lambda p: -files[p])
        shown = ", ".join(os.path.relpath(p, cwd) if p.startswith(cwd) else p
                          for p in names[:6])
        more = " (+%d more)" % (len(names) - 6) if len(names) > 6 else ""
        st.update(files={}, lines=0, nudges=st.get("nudges", 0) + 1)
        log("nudge session %s: %d files, %d lines" % (sid[:8], len(names), lines))
        reason = (
            "Experience Guardian: %d UI file(s) changed (~%d lines) since the last experience "
            "review: %s%s.\n"
            "If this finishes a user-facing feature or a meaningful milestone, run the "
            "experience-guardian agent now (Agent tool, subagent_type experience-guardian) "
            "or the /experience-review skill, mode review; give it the changed files, the URL or run command, and what the "
            "feature is for), fix any BLOCKER or MAJOR findings, and report its scorecard. "
            "If the change is trivial, not user-facing, or you're mid-way and will review at "
            "the end, say so in one line (\"Experience review skipped: <reason>\") and finish."
            % (len(names), lines, shown, more))
        cfg = repo_config(repo_root(os.path.join(cwd, "x")))
        if cfg and cfg.get("standard"):
            reason += (" Brief the reviewer to score against the repo standard %s and cite its "
                       "rule ids. If it finds a defect class the standard doesn't cover yet, "
                       "apply its 'Standard updates' proposal (rule text, rule with examples, "
                       "Changelog line)." % cfg["standard"])
        parts.append(reason)

    save_state(sid, st)
    if not parts:
        return None
    prune_old_state()
    return {"decision": "block", "reason": "\n\n".join(parts)}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    try:
        fn = {"post-edit": post_edit, "post-bash": post_bash, "post-agent": post_agent,
              "stop": stop}.get(mode)
        res = fn(data) if fn else None
    except Exception as e:  # never break the session
        log("error in %s: %r" % (mode, e))
        res = None
    if res:
        sys.stdout.write(json.dumps(res))


if __name__ == "__main__":
    main()
