#!/usr/bin/env python3
"""Tests for eg-hook.py. Run: /usr/bin/python3 -I ~/.claude/experience-guardian/test_eg_hook.py"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "eg-hook.py")
spec = importlib.util.spec_from_file_location("eg_hook", HOOK)
eg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eg)


def wr(p, body):
    with open(p, "w") as f:
        f.write(body)


def run(mode, payload, env=None):
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-I", HOOK, mode], input=json.dumps(payload),
                       capture_output=True, text=True, env=e, timeout=10)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else None


class Lint(unittest.TestCase):
    def l(self, name, new, full=None):
        return eg.lint("/r/src/" + name, new, full if full is not None else new,
                       {("%s::%s" % (None, "prefers-reduced-motion")): False,
                        ("%s::%s" % (None, "disableAnimations")): False})

    def test_hardcoded_color_css(self):
        self.assertTrue(any("hardcoded color" in f for f in self.l("card.css", ".a{color:#fff}")))

    def test_token_definitions_allowed(self):
        self.assertEqual(self.l("card.css", ":root{\n  --ink: #fff;\n}"), [])
        self.assertEqual(self.l("tokens.css", ".a{color:#fff}"), [])

    def test_issue_numbers_not_colors(self):
        self.assertEqual(self.l("Row.tsx", "<p>Fixed in PR #415 and #add</p>"), [])

    def test_inline_style_color(self):
        f = self.l("Row.tsx", "<p style={{ color: '#ff0000' }}>x</p>")
        self.assertTrue(any("#ff0000" in x for x in f), f)

    def test_outline_none(self):
        self.assertTrue(any("outline" in f for f in self.l("b.css", "button{outline:none}")))
        self.assertFalse(any("outline" in f for f in self.l(
            "b.css", "button{outline:none}", "button:focus-visible{box-shadow:0 0 0 2px}")))

    def test_transition_all_and_slow(self):
        f = self.l("b.css", ".p{transition: all 900ms ease}")
        self.assertTrue(any("transition: all" in x for x in f))
        self.assertTrue(any("900ms" in x for x in f))
        self.assertEqual(self.l("b.css", ".s{animation: spin 1.2s linear infinite}\n"
                                "@media (prefers-reduced-motion: reduce){.s{animation:none}}"), [])

    def test_reduced_motion_missing(self):
        f = self.l("b.css", "@keyframes pop{from{opacity:0}}")
        self.assertTrue(any("reduced" in x for x in f))

    def test_markup_a11y(self):
        f = self.l("C.tsx", '<div onClick={go}>x</div><img src="a.png">')
        self.assertTrue(any("non-interactive" in x for x in f))
        self.assertTrue(any("alt" in x for x in f))
        self.assertEqual(self.l("C.tsx", '<button onClick={go}>x</button><img src="a" alt="">'), [])

    def test_native_dialog(self):
        self.assertTrue(any("native" in x for x in self.l("C.tsx", "if (confirm('Delete?')) del()")))

    def test_dart(self):
        f = self.l("w.dart", "Container(color: Color(0xFF112233), child: GestureDetector(onTap: f))")
        self.assertTrue(any("hardcoded" in x for x in f))
        self.assertTrue(any("Semantics" in x for x in f))

    def test_file_filter(self):
        self.assertTrue(eg.is_ui_file("/r/web/src/App.tsx"))
        self.assertFalse(eg.is_ui_file("/r/web/src/App.test.tsx"))
        self.assertFalse(eg.is_ui_file("/r/node_modules/x/a.css"))
        self.assertFalse(eg.is_ui_file("/r/src/api.ts"))
        self.assertFalse(eg.is_ui_file("/r/test/widget_test.dart"))
        self.assertTrue(eg.is_ui_file("/r/lib/screens/home_screen.dart"))


class Flow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, ".git"))
        self.sid = "test-%d" % os.getpid()
        self.env = {"HOME": self.tmp, "CLAUDE_CODE_ENTRYPOINT": "cli"}
        os.makedirs(os.path.join(self.tmp, ".claude", "experience-guardian"))

    def edit(self, name, n):
        p = os.path.join(self.tmp, "src", name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        body = "\n".join(".a%d{margin:0}" % i for i in range(n))
        wr(p, body)
        return run("post-edit", {"session_id": self.sid, "cwd": self.tmp, "tool_name": "Write",
                                 "tool_input": {"file_path": p, "content": body}}, self.env)

    def stop(self, **kw):
        d = {"session_id": self.sid, "cwd": self.tmp, "stop_hook_active": False}
        d.update(kw)
        return run("stop", d, self.env)

    def test_small_change_no_nudge(self):
        self.edit("a.css", 5)
        self.assertIsNone(self.stop())

    def test_big_change_nudges_once(self):
        self.edit("a.css", 40)
        r = self.stop()
        self.assertEqual(r["decision"], "block")
        self.assertIn("src/a.css", r["reason"])
        self.assertIsNone(self.stop())  # batch reset: no second nudge

    def test_nudge_names_skill_and_eg_home_holds_state(self):
        alt = os.path.join(self.tmp, "eg-home")
        self.env["EG_HOME"] = alt
        self.edit("a.css", 40)
        self.assertTrue(os.listdir(os.path.join(alt, "state")))
        r = self.stop()
        self.assertIn("/experience-review", r["reason"])

    def test_stop_hook_active_passes(self):
        self.edit("a.css", 40)
        self.assertIsNone(self.stop(stop_hook_active=True))

    def test_review_resets(self):
        self.edit("a.css", 40)
        run("post-agent", {"session_id": self.sid, "tool_name": "Agent",
                           "tool_input": {"subagent_type": "experience-guardian"}}, self.env)
        self.assertIsNone(self.stop())

    def test_resumed_guardian_counts_as_review(self):
        run("post-agent", {"session_id": self.sid, "tool_name": "Agent",
                           "tool_input": {"subagent_type": "experience-guardian"},
                           "tool_response": "Async agent launched. agentId: a700fc4 (internal)"},
            self.env)
        self.edit("a.css", 40)
        run("post-agent", {"session_id": self.sid, "tool_name": "SendMessage",
                           "tool_input": {"to": "a700fc4", "message": "re-check"}}, self.env)
        self.assertIsNone(self.stop())
        self.edit("b.css", 40)
        run("post-agent", {"session_id": self.sid, "tool_name": "SendMessage",
                           "tool_input": {"to": "someone-else", "message": "hi"}}, self.env)
        self.assertEqual(self.stop()["decision"], "block")

    def test_many_files_nudge(self):
        for n in "abc":
            self.edit(n + ".css", 2)
        self.assertEqual(self.stop()["decision"], "block")

    def test_headless_skipped_and_optout(self):
        self.edit("a.css", 40)
        env = dict(self.env, CLAUDE_CODE_ENTRYPOINT="sdk-cli")
        self.assertIsNone(run("stop", {"session_id": self.sid, "cwd": self.tmp}, env))
        wr(os.path.join(self.tmp, ".experience-guardian.off"), "")
        self.assertIsNone(self.stop())

    def test_lint_output_shape(self):
        p = os.path.join(self.tmp, "src", "x.css")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        wr(p, ".a{color:#123456}")
        r = run("post-edit", {"session_id": self.sid, "tool_name": "Edit",
                              "tool_input": {"file_path": p, "old_string": "",
                                             "new_string": ".a{color:#123456}"}}, self.env)
        self.assertEqual(r["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        self.assertIn("#123456", r["hookSpecificOutput"]["additionalContext"])

    def test_garbage_input_is_silent(self):
        r = subprocess.run([sys.executable, "-I", HOOK, "stop"], input="not json",
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


class RepoStandard(unittest.TestCase):
    """Rules from a repo's .experience-guardian.json and the standard reminder."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, ".git"))
        os.makedirs(os.path.join(self.d, "web", "src"))
        cfg = {"standard": "web/UI.md", "paths": ["web/src/"], "exclude": ["opengraph"],
               "cssHoverMedia": True,
               "rules": [{"id": "V1", "ext": [".tsx"], "pattern": "\\btext-white\\b",
                          "message": "use a token"},
                         {"id": "I2", "ext": [".tsx"],
                          "pattern": "(?<![-\\w:])outline-none\\b(?![^\"]*focus-visible:ring)",
                          "message": "focus lost"}]}
        wr(os.path.join(self.d, ".experience-guardian.json"), json.dumps(cfg))

    def edit(self, rel, body, sid="t-repo"):
        p = os.path.join(self.d, rel)
        wr(p, body)
        return run("post-edit", {"session_id": sid, "tool_name": "Write", "cwd": self.d,
                                 "tool_input": {"file_path": p, "content": body}})

    def test_rule_hits_cite_id_and_standard(self):
        out = self.edit("web/src/a.tsx", '<b className="text-white">x</b>', "s1")
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("[V1]", ctx)
        self.assertIn("web/UI.md", ctx)

    def test_reminder_once_then_silent(self):
        first = self.edit("web/src/b.tsx", "<p>ok</p>", "s2")
        self.assertIn("UI/UX standard", first["hookSpecificOutput"]["additionalContext"])
        self.assertIsNone(self.edit("web/src/c.tsx", "<p>ok</p>", "s2"))

    def test_out_of_scope_and_excluded(self):
        self.edit("web/src/b.tsx", "<p>ok</p>", "s3")
        self.assertIsNone(self.edit("web/src/opengraph-image.tsx",
                                    '<b className="text-white">x</b>', "s3"))

    def test_outline_with_ring_ok(self):
        self.edit("web/src/b.tsx", "<p>ok</p>", "s4")
        self.assertIsNone(self.edit(
            "web/src/d.tsx", '<a className="focus-visible:outline-none focus-visible:ring-2">x</a>',
            "s4"))
        out = self.edit("web/src/e.tsx", '<a className="outline-none">x</a>', "s4")
        self.assertIn("[I2]", out["hookSpecificOutput"]["additionalContext"])

    def test_css_hover_outside_media(self):
        self.edit("web/src/b.tsx", "<p>ok</p>", "s5")
        out = self.edit("web/src/x.css", ".card:hover { color: var(--primary); }", "s5")
        self.assertIn("[I3]", out["hookSpecificOutput"]["additionalContext"])
        self.assertIsNone(self.edit(
            "web/src/y.css", "@media (hover: hover) { .card:hover { color: var(--primary); } }",
            "s5"))


class GatesAndDigest(unittest.TestCase):
    """Bash-written files, id-specific ignores, the per-agent digest and the stop re-check,
    against a real temporary git repo."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.home = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.home, ".claude", "experience-guardian"))
        self.env = {"HOME": self.home, "CLAUDE_CODE_ENTRYPOINT": "cli"}
        g = lambda *a: subprocess.run(["git", "-C", self.d] + list(a), check=True,
                                      capture_output=True)
        g("init", "-q")
        g("config", "user.email", "t@example.com")
        g("config", "user.name", "t")
        os.makedirs(os.path.join(self.d, "web", "src"))
        cfg = {"standard": "web/UI.md", "paths": ["web/src/"], "wildcardIgnoreIds": ["A1"],
               "gates": "pre-commit blocks findings",
               "rules": [{"id": "V1", "ext": [".tsx"], "pattern": "\\btext-white\\b",
                          "message": "use a token"},
                         {"id": "M2", "ext": [".tsx"], "pattern": "\\btransition-all\\b",
                          "message": "list properties"}]}
        wr(os.path.join(self.d, ".experience-guardian.json"), json.dumps(cfg))
        wr(os.path.join(self.d, "web", "UI.md"),
           "# UI\n**V1 Tokens only.** x\n**M2 Timing.** y\n\n## Changelog\n\n"
           "- 2026-12-08: newest entry\n- 2026-12-01: older entry\n")
        wr(os.path.join(self.d, "web", "src", "ok.tsx"), "<p>ok</p>\n")
        g("add", "-A")
        g("commit", "-qm", "init")

    def bash(self, sid, agent=None):
        d = {"session_id": sid, "cwd": self.d, "tool_name": "Bash",
             "tool_input": {"command": "sed -i ..."}}
        if agent:
            d["agent_id"] = agent
        return run("post-bash", d, self.env)

    def ctx(self, out):
        return out["hookSpecificOutput"]["additionalContext"] if out else ""

    def test_digest_lists_rules_changelog_and_gates(self):
        wr(os.path.join(self.d, "web", "src", "ok.tsx"), "<p>ok</p>\n<p>more</p>\n")
        c = self.ctx(self.bash("g1"))
        self.assertIn("V1 Tokens only", c)
        self.assertIn("M2 Timing", c)
        self.assertIn("2026-12-08: newest entry", c)
        self.assertIn("pre-commit blocks findings", c)

    def test_digest_once_per_agent(self):
        p = os.path.join(self.d, "web", "src", "ok.tsx")
        wr(p, "<p>ok</p>\n<p>a</p>\n")
        self.assertIn("Rules (ids", self.ctx(self.bash("g2")))
        wr(p, "<p>ok</p>\n<p>a</p>\n<p>b</p>\n")
        self.assertIsNone(self.bash("g2"))  # same agent: silent, nothing to report
        wr(p, "<p>ok</p>\n<p>a</p>\n<p>b</p>\n<p>c</p>\n")
        self.assertIn("Rules (ids", self.ctx(self.bash("g2", agent="sub-1")))  # subagent

    def test_bash_written_file_is_linted_once(self):
        self.bash("g3")  # take the digest
        p = os.path.join(self.d, "web", "src", "ok.tsx")
        wr(p, '<p>ok</p>\n<p className="text-white">x</p>\n')
        c = self.ctx(self.bash("g3"))
        self.assertIn("[V1]", c)
        self.assertIn("web/src/ok.tsx", c)
        self.assertIsNone(self.bash("g3"))  # already reported: not repeated

    def test_untracked_file_and_named_ignore(self):
        self.bash("g4")
        p = os.path.join(self.d, "web", "src", "new.tsx")
        wr(p, '{/* ui-audit-ignore: V1 white on the video scrim */}\n'
              '<a className="text-white transition-all">x</a>\n')
        c = self.ctx(self.bash("g4"))
        self.assertIn("[M2]", c)
        self.assertNotIn("[V1]", c)

    def test_wildcard_ignore(self):
        self.bash("g5")
        wr(os.path.join(self.d, "web", "src", "p.tsx"),
           '{/* ui-audit-ignore: A1 partner card, not restyled */}\n'
           '<a className="text-white transition-all">x</a>\n')
        c = self.ctx(self.bash("g5"))  # the digest arrives with the first UI change
        self.assertIn("Rules (ids", c)
        self.assertNotIn("[V1]", c)
        self.assertNotIn("[M2]", c)

    def test_stop_blocks_once_on_unresolved_findings(self):
        p = os.path.join(self.d, "web", "src", "ok.tsx")
        body = '<p>ok</p>\n<p className="text-white">x</p>\n'
        wr(p, body)
        run("post-edit", {"session_id": "g6", "cwd": self.d, "tool_name": "Write",
                          "tool_input": {"file_path": p, "content": body}}, self.env)
        r = run("stop", {"session_id": "g6", "cwd": self.d}, self.env)
        self.assertEqual(r["decision"], "block")
        self.assertIn("[V1]", r["reason"])
        self.assertIn("pre-commit", r["reason"])
        self.assertIsNone(run("stop", {"session_id": "g6", "cwd": self.d}, self.env))
        wr(p, '<p>ok</p>\n<p className="text-[var(--fg)]">x</p>\n')  # fixed: nothing to say
        self.assertIsNone(run("stop", {"session_id": "g6", "cwd": self.d}, self.env))

    def test_worktree_paths_are_ui_files(self):
        self.assertTrue(eg.is_ui_file("/r/app/.claude/worktrees/feat-x/web/src/a.tsx"))
        self.assertFalse(eg.is_ui_file("/Users/x/.claude/agent-memory/notes.css"))
        self.assertFalse(eg.is_ui_file("/r/app/.claude/skills/demo/a.tsx"))

    def test_parse_ignore(self):
        self.assertEqual(eg.parse_ignore("{/* ui-audit-ignore: V5 M2 card title */}"),
                         (["V5", "M2"], "card title"))
        self.assertEqual(eg.parse_ignore("// ui-audit-ignore V4: redirect only"),
                         (["V4"], "redirect only"))
        self.assertIsNone(eg.parse_ignore("plain"))
        self.assertIsNone(eg.parse_ignore("docs mention ui-audit-ignore: V1 in prose"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
