#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 148 (check_security_route_realrequest.py).

Run: python3 scripts/lib/test_check_security_route_realrequest.py
"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_security_route_realrequest as gate  # noqa: E402

INFO = "<?xml version=\"1.0\"?>\n<info><id>demo</id><namespace>Demo</namespace></info>\n"
ROUTES = """<?php
return [
    'routes' => [
        ['name' => 'invoice#index', 'url' => '/api/invoices', 'verb' => 'GET'],
        ['name' => 'invoice#approve', 'url' => '/api/invoices/{id}/approve', 'verb' => 'POST'],
        ['name' => 'invoice#purge', 'url' => '/api/invoices/{id}', 'verb' => 'DELETE'],
    ],
    'ocs' => [
        ['name' => 'invoice#sign', 'url' => '/api/invoices/{id}/sign', 'verb' => 'PUT',
         'requirements' => ['id' => '[0-9]+']],
    ],
];
"""
CONTROLLER = """<?php
namespace OCA\\Demo\\Controller;

class InvoiceController extends Controller
{
    #[NoAdminRequired]
    public function index(): JSONResponse { return new JSONResponse([]); }

    #[NoAdminRequired]
    public function approve(int $id): JSONResponse { return new JSONResponse([]); }

    public function purge(int $id): JSONResponse { return new JSONResponse([]); }

    /**
     * @NoAdminRequired
     */
    public function sign(int $id): JSONResponse { return new JSONResponse([]); }
}
"""


def collection(*requests) -> str:
    return json.dumps({"info": {"name": "demo"}, "item": [
        {"name": f"{m} {u}", "request": {"method": m, "url": {"raw": u}}} for m, u in requests]})


def tree(extra: dict | None = None) -> Path:
    root = Path(tempfile.mkdtemp(prefix="gate148-"))
    files = {"appinfo/info.xml": INFO, "appinfo/routes.php": ROUTES,
             "lib/Controller/InvoiceController.php": CONTROLLER}
    files.update(extra or {})
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def run(root: Path, *args) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = gate.main(["check_security_route_realrequest.py", str(root), *args])
    return rc, buf.getvalue()


APPROVE = ("POST", "{{base}}/index.php/apps/demo/api/invoices/{{id}}/approve")
SIGN = ("PUT", "{{base}}/ocs/v2.php/apps/demo/api/invoices/7/sign")


class RealRequestTest(unittest.TestCase):

    def test_untested_non_admin_state_changing_routes_are_findings(self):
        rc, out = run(tree())
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("POST /api/invoices/{id}/approve", out)
        self.assertIn("PUT /api/invoices/{id}/sign", out)
        self.assertIn("2 finding(s)", out)

    def test_admin_only_and_read_routes_are_not_checked(self):
        _, out = run(tree())
        self.assertNotIn("invoice#purge", out)
        self.assertNotIn("invoice#index", out)
        self.assertIn("checked 2 state-changing", out)

    def test_newman_request_with_same_method_covers(self):
        rc, out = run(tree({"tests/integration/demo.postman_collection.json": collection(APPROVE, SIGN)}))
        self.assertEqual(rc, gate.EXIT_PASS, out)

    def test_newman_request_with_other_method_does_not_cover(self):
        rc, out = run(tree({"tests/integration/demo.postman_collection.json": collection(
            ("GET", APPROVE[1]), SIGN)}))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("approve", out)

    def test_sibling_route_does_not_cover(self):
        rc, out = run(tree({"tests/integration/demo.postman_collection.json": collection(
            ("POST", "{{base}}/index.php/apps/demo/api/invoices/{{id}}/reject"), SIGN)}))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("approve", out)

    def test_e2e_spec_reaching_the_url_covers(self):
        spec = ("import { test } from '@playwright/test'\n"
                "test('approve', async ({ request }) => {\n"
                "  await request.post(`/index.php/apps/demo/api/invoices/${id}/approve`)\n"
                "  await request.put(`/ocs/v2.php/apps/demo/api/invoices/${id}/sign`)\n})\n")
        rc, out = run(tree({"tests/e2e/invoices.spec.ts": spec}))
        self.assertEqual(rc, gate.EXIT_PASS, out)

    def test_e2e_url_built_from_a_base_constant_covers(self):
        spec = ("const API = '/index.php/apps/demo/api'\n"
                "const OCS = `/ocs/v2.php/apps/demo/api`\n"
                "test('approve', async ({ request }) => {\n"
                "  await request.post(`${API}/invoices/${id}/approve`)\n"
                "  await request.put(`${OCS}/invoices/${id}/sign`)\n})\n")
        rc, out = run(tree({"tests/e2e/invoices.spec.ts": spec}))
        self.assertEqual(rc, gate.EXIT_PASS, out)

    def test_url_in_an_e2e_comment_does_not_cover(self):
        spec = ("// TODO: request.post('/index.php/apps/demo/api/invoices/1/approve')\n"
                "// TODO: request.put('/ocs/v2.php/apps/demo/api/invoices/1/sign')\n")
        rc, _ = run(tree({"tests/e2e/invoices.spec.ts": spec}))
        self.assertEqual(rc, gate.EXIT_FAIL)

    def test_phpunit_controller_test_does_not_cover(self):
        test = ("<?php\nclass InvoiceControllerTest extends TestCase {\n"
                "  public function testApprove() { $this->controller->approve(1); $this->controller->sign(1); }\n}\n")
        rc, _ = run(tree({"tests/Unit/Controller/InvoiceControllerTest.php": test}))
        self.assertEqual(rc, gate.EXIT_FAIL)

    def test_no_routes_file_is_not_applicable(self):
        root = Path(tempfile.mkdtemp(prefix="gate148-"))
        rc, _ = run(root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_new_route_needs_a_newman_case(self):
        root = tree({"tests/integration/demo.postman_collection.json": collection(APPROVE, SIGN)})
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        subprocess.run(git[:1] + ["init", "-q"], cwd=root, check=True)
        subprocess.run(git + ["add", "-A"], cwd=root, check=True)
        subprocess.run(git + ["commit", "-q", "-m", "base"], cwd=root, check=True)
        routes = ROUTES.replace(
            "['name' => 'invoice#index', 'url' => '/api/invoices', 'verb' => 'GET'],",
            "['name' => 'invoice#index', 'url' => '/api/invoices', 'verb' => 'GET'],\n"
            "        ['name' => 'invoice#export', 'url' => '/api/invoices/export', 'verb' => 'GET'],")
        (root / "appinfo" / "routes.php").write_text(routes, encoding="utf-8")
        rc, out = run(root, "--base", "HEAD")
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("new route GET /api/invoices/export", out)
        self.assertIn("1 new route(s) since HEAD", out)

    def test_unreadable_base_is_an_error(self):
        rc, _ = run(tree(), "--base", "no-such-ref")
        self.assertEqual(rc, gate.EXIT_ERROR)


if __name__ == "__main__":
    unittest.main()
