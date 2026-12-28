#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_login_password_use (gate-126). Run with:

    python3 scripts/lib/test_check_login_password_use.py
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_login_password_use as clp  # noqa: E402


def _write(root: Path, rel: str, content: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def _basic(password: str) -> dict:
    return {"type": "basic", "basic": [{"key": "username", "value": "admin"},
                                       {"key": "password", "value": password}]}


def _collection(items, auth=None, description="") -> str:
    data = {"info": {"name": "c", "description": description}, "item": items}
    if auth:
        data["auth"] = auth
    return json.dumps(data)


def _request(name, url, auth=None) -> dict:
    req = {"method": "GET", "url": url}
    if auth:
        req["auth"] = auth
    return {"name": name, "request": req}


class LoginPasswordUseTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)

    def run_gate(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = clp.main(["x", str(self.root)])
        return rc, out.getvalue()

    def test_app_password_is_clean(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("list", "{{base_url}}/index.php/apps/x/api",
                                     _basic("{{admin_app_password}}"))]))
        rc, out = self.run_gate()
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 1 request(s)", out)

    def test_login_password_variable_is_flagged(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("list", "{{base_url}}/index.php/apps/x/api",
                                     _basic("{{admin_password}}"))]))
        rc, out = self.run_gate()
        self.assertEqual(rc, 1)
        self.assertIn("N1 tests/a.postman_collection.json", out)
        self.assertIn("FAIL: 1 finding", out)

    def test_literal_admin_is_flagged(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("list", "/api", _basic("admin"))]))
        self.assertEqual(self.run_gate()[0], 1)

    def test_allow_listed_endpoint_may_use_login_password(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("mint", "{{base_url}}/ocs/v2.php/core/getapppassword?x=1",
                                     _basic("{{admin_password}}"))]))
        self.assertEqual(self.run_gate()[0], 0)

    def test_collection_auth_is_inherited_by_requests(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("list", "/api")], auth=_basic("{{alice_password}}")))
        rc, out = self.run_gate()
        self.assertEqual(rc, 1)
        self.assertIn("{{alice_password}}", out)

    def test_folder_auth_overrides_collection_auth(self):
        folder = {"name": "f", "auth": _basic("{{admin_app_password}}"),
                  "item": [_request("list", "/api")]}
        _write(self.root, "tests/a.postman_collection.json",
               _collection([folder], auth=_basic("{{admin_password}}")))
        self.assertEqual(self.run_gate()[0], 0)

    def test_exclusion_with_reason_skips_collection(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("list", "/api", _basic("{{admin_password}}"))],
                           description="@login-password exclude covers password rotation"))
        self.assertEqual(self.run_gate()[0], 0)

    def test_exclusion_without_reason_is_a_finding(self):
        _write(self.root, "tests/a.postman_collection.json",
               _collection([_request("list", "/api", _basic("{{admin_password}}"))],
                           description="@login-password exclude"))
        rc, out = self.run_gate()
        self.assertEqual(rc, 1)
        self.assertIn("X1", out)

    def test_playwright_http_credentials_with_login_password(self):
        _write(self.root, "tests/e2e/api.spec.ts",
               "const ctx = await request.newContext({\n"
               "  httpCredentials: { username: 'admin', password: process.env.ADMIN_PASSWORD },\n"
               "})\n")
        rc, out = self.run_gate()
        self.assertEqual(rc, 1)
        self.assertIn("P1 tests/e2e/api.spec.ts:2", out)

    def test_playwright_http_credentials_with_app_password(self):
        _write(self.root, "tests/e2e/api.spec.ts",
               "const ctx = await request.newContext({\n"
               "  httpCredentials: { username: 'admin', password: process.env.ADMIN_APP_PASSWORD },\n"
               "})\n")
        self.assertEqual(self.run_gate()[0], 0)

    def test_per_test_login_form_is_flagged_but_global_setup_is_not(self):
        fill = "await page.getByLabel('Password').fill('admin')\n"
        _write(self.root, "tests/e2e/page.spec.ts", fill)
        _write(self.root, "tests/e2e/global-setup.ts", fill)
        rc, out = self.run_gate()
        self.assertEqual(rc, 1)
        self.assertIn("P2 tests/e2e/page.spec.ts:1", out)
        self.assertNotIn("global-setup", out)

    def test_marker_above_a_line_excludes_it(self):
        _write(self.root, "tests/e2e/page.spec.ts",
               "// @login-password exclude covers the sign-in page itself\n"
               "await page.getByLabel('Password').fill('admin')\n")
        self.assertEqual(self.run_gate()[0], 0)

    def test_nothing_in_scope_exits_4(self):
        _write(self.root, "README.md", "x")
        self.assertEqual(self.run_gate()[0], 4)

    def test_request_path_forms(self):
        self.assertEqual(clp.request_path("{{base_url}}/ocs/v2.php/core/apppassword?a=1"),
                         "/ocs/v2.php/core/apppassword")
        self.assertEqual(clp.request_path({"path": ["login", "confirm"]}), "/login/confirm")
        self.assertEqual(clp.request_path("http://localhost:8080/x/y"), "/x/y")


if __name__ == "__main__":
    unittest.main()
