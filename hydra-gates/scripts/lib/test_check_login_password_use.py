#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for check_login_password_use.py (.github#1314).

Run: python3 scripts/lib/test_check_login_password_use.py
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_login_password_use as gate  # noqa: E402


def basic(password):
    return {"type": "basic", "basic": [{"key": "username", "value": "{{admin_user}}"}, {"key": "password", "value": password}]}


def request(name, url, auth=None):
    req = {"method": "GET", "url": {"raw": "{{base_url}}" + url}}
    if auth:
        req["auth"] = auth
    return {"name": name, "request": req}


class GateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "tests" / "postman").mkdir(parents=True)
        (self.root / "tests" / "e2e").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def collection(self, data):
        (self.root / "tests" / "postman" / "a.postman_collection.json").write_text(json.dumps(data))

    def test_login_password_on_an_app_route_is_reported(self):
        self.collection({"item": [request("list", "/index.php/apps/x/api/objects", basic("{{admin_password}}"))]})
        findings = gate.check(self.root)
        self.assertEqual(len(findings), 1)
        self.assertIn("'list'", findings[0])
        self.assertIn("{{admin_password}}", findings[0])

    def test_app_password_passes(self):
        self.collection({"item": [request("list", "/index.php/apps/x/api/objects", basic("{{admin_app_password}}"))]})
        self.assertEqual(gate.check(self.root), [])

    def test_allow_listed_core_endpoint_passes(self):
        self.collection({"item": [request("token", "/ocs/v2.php/core/getapppassword", basic("{{admin_password}}"))]})
        self.assertEqual(gate.check(self.root), [])

    def test_collection_auth_is_inherited_through_folders(self):
        self.collection({
            "auth": basic("{{admin_password}}"),
            "item": [{"name": "folder", "item": [request("one", "/apps/x/a"), request("two", "/apps/x/b", basic("{{admin_app_password}}"))]}],
        })
        findings = gate.check(self.root)
        self.assertEqual(len(findings), 1)
        self.assertIn("folder / one", findings[0])

    def test_seeded_user_login_password_is_reported(self):
        self.collection({"item": [request("u", "/apps/x/a", basic("{{bram_password}}"))]})
        self.assertEqual(len(gate.check(self.root)), 1)

    def test_playwright_http_credentials(self):
        spec = self.root / "tests" / "e2e" / "a.spec.ts"
        spec.write_text(
            "const ctx = await request.newContext({ httpCredentials: { username: 'admin', password: process.env.ADMIN_PASSWORD } })\n"
            "const ok = await request.newContext({ httpCredentials: { username: 'admin', password: process.env.ADMIN_APP_PASSWORD } })\n"
            "await page.fill('#password', process.env.ADMIN_PASSWORD)\n"
        )
        findings = gate.check(self.root)
        self.assertEqual(len(findings), 1)
        self.assertIn("a.spec.ts:1:", findings[0])

    def test_main_exit_codes(self):
        self.assertEqual(gate.main([str(self.root)]), 0)
        self.collection({"item": [request("list", "/apps/x/a", basic("{{admin_password}}"))]})
        self.assertEqual(gate.main([str(self.root)]), 1)
        self.assertEqual(gate.main([]), 2)


if __name__ == "__main__":
    unittest.main()
