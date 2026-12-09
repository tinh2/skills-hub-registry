"""python3 -m unittest scripts/test_scrub.py  (runs against a fake home; no real files touched)"""
import io
import json
import os
import random
import string
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib import reload
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def rand(n, chars=string.ascii_letters + string.digits):
    r = random.Random(n * 7919)
    while True:
        s = "".join(r.choice(chars) for _ in range(n))
        if any(c.isdigit() for c in s) and any(c.isalpha() for c in s):
            return s


# Built at runtime so no key-shaped literal lives in the repo.
NPM = "npm_" + rand(36)
LINEAR = "lin_api_" + rand(40)
PASTED = rand(43, string.ascii_letters + string.digits + "_")
OAUTH_N = "nQ" + rand(23)
DOC_AWS = "AKIA" + "IOSFODNN7" + "EXAMPLE"  # AWS's published documentation example
GIT_SHA = "3f2a9c1d" * 5
STATE = rand(44, string.ascii_letters + string.digits + "_")  # starts with n: sits right after a JSON \n escape


class ScrubTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        os.environ["SCRUB_HOME"] = str(self.home)
        os.environ["SCRUB_STATE"] = str(Path(self.tmp.name) / "state")
        import scrub
        self.s = reload(scrub)
        c = self.home / ".claude"
        (c / "projects/p").mkdir(parents=True)
        prompts = [
            {"display": f"save this api key in the vault {PASTED}"},
            {"display": f"here is the linear key {LINEAR}"},
            {"display": f"client id and secret:\n{OAUTH_N}"},
            {"display": f"rename build-cache-2026-v2 and commit {GIT_SHA}"},
            {"display": f"the token is {DOC_AWS} in the docs"},
            {"display": f"login token flow https://x.dev/auth?code_challenge={STATE}&state=1"},
            {"display": "fixture token ghp_" + "a" * 36 + " and task-blend-four-ways-to-copy-skill and GOCSPX-your-client-secret"},
        ]
        (c / "history.jsonl").write_text("\n".join(json.dumps(p) for p in prompts) + "\n")
        transcript = [
            {"type": "user", "message": f"ran npm publish with {NPM}"},
            {"type": "tool", "text": f"echo {PASTED} done"},
        ]
        (c / "projects/p/s.jsonl").write_text("\n".join(json.dumps(t) for t in transcript) + "\n")
        (self.home / ".zsh_history").write_bytes(f": 1:0;export NPM_TOKEN={NPM}\n".encode())

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = self.s.main(list(argv))
        return code, out.getvalue()

    def values(self):
        return {i["value"]: i for i in json.loads(self.s.CANDIDATES.read_text())["items"]}

    def test_scan_finds_pastes_and_skips_noise(self):
        code, out = self.run_cmd("scan")
        self.assertEqual(code, 0)
        v = self.values()
        for secret in (NPM, LINEAR, PASTED, OAUTH_N):
            self.assertIn(secret, v)
        self.assertEqual(v[NPM]["kind"], "npm-token")
        self.assertNotIn(DOC_AWS, v)
        self.assertFalse(any("build-cache" in k or k.startswith("3f2a9c") for k in v))
        self.assertNotIn(STATE, v, "URL params like OAuth state are not secrets")
        self.assertFalse(any(k.startswith(("ghp_aaaa", "sk-blend", "GOCSPX-your")) for k in v), list(v))
        for secret in (NPM, LINEAR, PASTED):
            self.assertNotIn(secret, out, "scan must print values masked")
        self.assertEqual(oct(self.s.CANDIDATES.stat().st_mode & 0o777), "0o600")

    def test_dry_run_changes_nothing(self):
        self.run_cmd("scan")
        before = (self.home / ".claude/history.jsonl").read_text()
        code, out = self.run_cmd("redact")
        self.assertIn("Dry run", out)
        self.assertEqual((self.home / ".claude/history.jsonl").read_text(), before)

    def test_apply_redacts_keeps_json_valid_and_verifies(self):
        self.run_cmd("scan")
        code, out = self.run_cmd("redact", "--apply")
        self.assertEqual(code, 0, out)
        for f in (".claude/history.jsonl", ".claude/projects/p/s.jsonl", ".zsh_history"):
            text = (self.home / f).read_text()
            for secret in (NPM, LINEAR, PASTED, OAUTH_N):
                self.assertNotIn(secret, text, f)
            if f.endswith(".jsonl"):
                for ln in text.split("\n"):
                    if ln.strip():
                        json.loads(ln)
        hist = [json.loads(l) for l in (self.home / ".claude/history.jsonl").read_text().splitlines()]
        self.assertIn("secret:\n[REDACTED:", hist[2]["display"])  # the \n escape survived
        code, out = self.run_cmd("verify")
        self.assertEqual(code, 0, out)

    def test_exclude_leaves_a_false_positive_alone(self):
        self.run_cmd("scan")
        pid = self.values()[PASTED]["id"]
        self.run_cmd("redact", "--apply", "--exclude", str(pid))
        self.assertIn(PASTED, (self.home / ".claude/history.jsonl").read_text())
        self.assertNotIn(NPM, (self.home / ".zsh_history").read_text())
        code, _ = self.run_cmd("verify")
        self.assertEqual(code, 0, "verify checks what was applied, not the excluded value")

    def test_binaries_are_never_read_or_rewritten(self):
        exe = self.home / ".codex/packages/bin/codex"
        exe.parent.mkdir(parents=True)
        blob = b"\x7fELF\x00\x00" + NPM.encode() + b"\x00tail"
        exe.write_bytes(blob)
        self.run_cmd("scan")
        self.assertNotIn(str(exe), {f for i in self.values().values() for f in i["files"]})
        self.run_cmd("redact", "--apply")
        self.assertEqual(exe.read_bytes(), blob)

    def test_clean_deletes_the_values(self):
        self.run_cmd("scan")
        self.run_cmd("clean")
        self.assertFalse(self.s.CANDIDATES.exists())


if __name__ == "__main__":
    unittest.main()
