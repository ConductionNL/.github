#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for mint_app_passwords.py (.github#1314).

Run: python3 scripts/lib/test_mint_app_passwords.py
"""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mint_app_passwords as mint  # noqa: E402


class FakeOcc:
    """Answers occ calls the way Nextcloud 35 does, and records them."""

    def __init__(self, users, fail=()):
        self.users = users
        self.fail = set(fail)
        self.calls = []

    def __call__(self, cmd, env):
        self.calls.append((cmd, env))
        if cmd[2] == "user:list":
            return subprocess.CompletedProcess(cmd, 0, json.dumps({u: u.title() for u in self.users}), "")
        uid = cmd[-1]
        if uid in self.fail:
            return subprocess.CompletedProcess(cmd, 1, "<error>Account does not exist</error>\n", "")
        lead = "" if "--password-from-env" in cmd else "No password provided. The generated app password will therefore have limited capabilities.\n"
        return subprocess.CompletedProcess(cmd, 0, f"{lead}app password:\ntok-{uid}\n", "")


class NamesTest(unittest.TestCase):
    def test_env_and_newman_names(self):
        self.assertEqual(mint.env_name("admin"), "ADMIN_APP_PASSWORD")
        self.assertEqual(mint.env_name("case-worker.1"), "CASE_WORKER_1_APP_PASSWORD")
        self.assertEqual(mint.newman_name("Case-Worker"), "case_worker_app_password")


class ParseTokenTest(unittest.TestCase):
    def test_reads_the_line_after_the_label(self):
        self.assertEqual(mint.parse_token("app password:\nabc123\n"), "abc123")

    def test_skips_the_limited_capabilities_notice(self):
        self.assertEqual(mint.parse_token("No password provided.\napp password:\nxyz\n"), "xyz")

    def test_no_token(self):
        self.assertIsNone(mint.parse_token("<error>Account does not exist</error>"))
        self.assertIsNone(mint.parse_token("app password:\n"))


class MintTest(unittest.TestCase):
    def test_admin_uses_the_login_password_and_others_do_not(self):
        occ = FakeOcc(["admin", "bram"])
        self.assertEqual(mint.mint("/srv", "admin", occ), "tok-admin")
        self.assertEqual(mint.mint("/srv", "bram", occ), "tok-bram")
        admin_cmd, admin_env = occ.calls[0]
        bram_cmd, _ = occ.calls[1]
        self.assertIn("--password-from-env", admin_cmd)
        self.assertEqual(admin_env["NC_PASS"], "admin")
        self.assertNotIn("--password-from-env", bram_cmd)
        self.assertEqual(admin_cmd[1], os.path.join("/srv", "occ"))

    def test_failure_raises(self):
        with self.assertRaises(RuntimeError):
            mint.mint("/srv", "ghost", FakeOcc([], fail=["ghost"]))

    def test_list_users_puts_admin_first(self):
        self.assertEqual(mint.list_users("/srv", FakeOcc(["zoe", "admin", "bram"])), ["admin", "bram", "zoe"])


class MainTest(unittest.TestCase):
    def run_main(self, occ, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            env_file = os.path.join(tmp, "env")
            args_file = os.path.join(tmp, "newman")
            out = io.StringIO()
            old = sys.stdout
            sys.stdout = out
            try:
                code = mint.main(["--server", "/srv", "--github-env", env_file, "--newman-args", args_file, *extra], occ)
            finally:
                sys.stdout = old
            with open(env_file, encoding="utf-8") as handle:
                env = handle.read()
            with open(args_file, encoding="utf-8") as handle:
                newman = handle.read()
            return code, out.getvalue(), env, newman

    def test_every_account_is_masked_and_exported(self):
        code, out, env, newman = self.run_main(FakeOcc(["admin", "bram"]))
        self.assertEqual(code, 0)
        self.assertIn("::add-mask::tok-admin", out)
        self.assertIn("::add-mask::tok-bram", out)
        self.assertLess(out.index("::add-mask::"), out.index("Minted"))
        self.assertEqual(env, "ADMIN_APP_PASSWORD=tok-admin\nBRAM_APP_PASSWORD=tok-bram\n")
        self.assertEqual(newman, "admin_app_password=tok-admin\nbram_app_password=tok-bram\n")

    def test_users_option_limits_the_accounts(self):
        occ = FakeOcc(["admin", "bram", "zoe"])
        code, _, env, _ = self.run_main(occ, "--users", "admin,zoe")
        self.assertEqual(code, 0)
        self.assertNotIn("BRAM", env)
        self.assertFalse(any(c[0][2] == "user:list" for c in occ.calls))

    def test_one_failure_still_exports_the_rest_and_exits_1(self):
        code, _, env, _ = self.run_main(FakeOcc(["admin", "ghost"], fail=["ghost"]))
        self.assertEqual(code, 1)
        self.assertEqual(env, "ADMIN_APP_PASSWORD=tok-admin\n")


class AllowListTest(unittest.TestCase):
    def test_allow_list_is_valid_and_reasoned(self):
        data = json.loads((Path(__file__).resolve().parent / "real_password_endpoints.json").read_text())
        paths = [e["path"] for e in data["endpoints"]]
        self.assertIn("/ocs/v2.php/core/getapppassword", paths)
        self.assertEqual(len(paths), len(set(paths)))
        for entry in data["endpoints"]:
            self.assertTrue(entry["path"].startswith("/"))
            self.assertTrue(entry["reason"].strip())


if __name__ == "__main__":
    unittest.main()
