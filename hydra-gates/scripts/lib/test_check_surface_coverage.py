#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 150 (check_surface_coverage.py): the census and the ratchet.

Run: python3 scripts/lib/test_check_surface_coverage.py
"""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_surface_coverage as gate  # noqa: E402

INFO = """<?xml version="1.0"?>
<info><id>demo</id><namespace>Demo</namespace>
    <settings>
        <admin>OCA\\Demo\\Settings\\AdminSettings</admin>
        <admin-section>OCA\\Demo\\Sections\\DemoSection</admin-section>
    </settings>
</info>
"""
ADMIN = "<?php\nnamespace OCA\\Demo\\Settings;\nclass AdminSettings implements ISettings {\n" \
        "    public function getSection(): string {\n        return 'demo';\n    }\n}\n"
SECTION = "<?php\nnamespace OCA\\Demo\\Sections;\nclass DemoSection implements IIconSection {\n" \
          "    public function getID(): string {\n        return 'demo';\n    }\n}\n"
WIDGET = "<?php\nnamespace OCA\\Demo\\Dashboard;\nclass CasesWidget implements IAPIWidget {\n" \
         "    public function getId(): string {\n        return 'demo_cases_widget';\n    }\n}\n"
ROUTES = "<?php\nreturn ['routes' => [\n" \
         "    ['name' => 'public#form', 'url' => '/public/forms/{token}', 'verb' => 'GET'],\n" \
         "    ['name' => 'public#data', 'url' => '/public/data', 'verb' => 'GET'],\n]];\n"
PUBLIC = "<?php\nnamespace OCA\\Demo\\Controller;\nclass PublicController extends Controller {\n" \
         "    #[PublicPage]\n    #[NoCSRFRequired]\n    public function form(string $token): PublicTemplateResponse {\n" \
         "        return new PublicTemplateResponse('demo', 'form');\n    }\n\n" \
         "    #[PublicPage]\n    public function data(): JSONResponse {\n        return new JSONResponse([]);\n    }\n}\n"
MANIFEST = {"version": "1.0.0", "menu": [], "pages": [
    {"id": "Dashboard", "route": "/", "type": "dashboard"},
    {"id": "Cases", "route": "/cases", "type": "index"},
    {"id": "CaseDetail", "route": "/cases/:id", "type": "detail"},
]}
FRAGMENT = {"pages": [{"id": "Reports", "route": "/reports", "type": "custom"}]}
SPEC_ALL = (
    "import { test } from '@playwright/test'\n"
    "const APP = '/index.php/apps/demo'\n"
    "test('pages', async ({ page }) => {\n"
    "  await page.goto(`${APP}/`)\n"
    "  await page.goto('/apps/demo/cases')\n"
    "  await page.goto(`/apps/demo/cases/${id}`)\n"
    "  await page.goto('/apps/demo/#/reports')\n"
    "  await page.goto('/index.php/settings/admin/demo')\n"
    "  await page.goto(`/apps/demo/public/forms/${token}`)\n"
    "  await expect(page.getByTestId('demo_cases_widget')).toBeVisible()\n"
    "})\n"
)


def tree(spec: str | None = SPEC_ALL, fragment: bool = True) -> Path:
    root = Path(tempfile.mkdtemp(prefix="gate150-"))
    files = {
        "appinfo/info.xml": INFO, "appinfo/routes.php": ROUTES,
        "lib/Settings/AdminSettings.php": ADMIN, "lib/Sections/DemoSection.php": SECTION,
        "lib/Dashboard/CasesWidget.php": WIDGET, "lib/Controller/PublicController.php": PUBLIC,
        "src/manifest.json": json.dumps(MANIFEST),
    }
    if fragment:
        files["src/manifest.d/10-reports.json"] = json.dumps(FRAGMENT)
    if spec is not None:
        files["tests/e2e/all.spec.ts"] = spec
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def run(root: Path, *args) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = gate.main(["check_surface_coverage.py", str(root), *args])
    return rc, buf.getvalue()


def git(root: Path, *args) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                   cwd=root, check=True, capture_output=True)


def commit_base(root: Path) -> None:
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")


@unittest.skipUnless(shutil.which("node"), "node is required to build the effective manifest")
class SurfaceCoverageTest(unittest.TestCase):

    def test_census_counts_every_surface_kind(self):
        surfaces, hit, error = gate.census(tree())
        self.assertIsNone(error)
        self.assertEqual(set(surfaces), {
            "page:Dashboard", "page:Cases", "page:CaseDetail", "page:Reports",
            "settings:admin/demo", "widget:demo_cases_widget", "public:public#form"})
        self.assertEqual(hit, set(surfaces))

    def test_json_public_route_is_not_a_page(self):
        surfaces, _, _ = gate.census(tree())
        self.assertNotIn("public:public#data", surfaces)

    def test_without_specs_nothing_is_reached(self):
        surfaces, hit, _ = gate.census(tree(spec=None))
        self.assertEqual(len(surfaces), 7)
        self.assertEqual(hit, set())

    def test_api_call_and_comment_do_not_reach_a_page(self):
        spec = ("// await page.goto('/apps/demo/cases')\n"
                "await request.get('/apps/demo/api/cases')\n")
        _, hit, _ = gate.census(tree(spec=spec))
        self.assertNotIn("page:Cases", hit)

    def test_sibling_route_does_not_reach_the_detail_page(self):
        _, hit, _ = gate.census(tree(spec="await page.goto('/apps/demo/cases/1/edit')\n"))
        self.assertNotIn("page:CaseDetail", hit)

    def test_no_base_is_not_applicable_with_the_stock(self):
        rc, out = run(tree())
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)
        self.assertIn("stock: 7 of 7 surface(s)", out)

    def test_no_surface_is_not_applicable(self):
        root = Path(tempfile.mkdtemp(prefix="gate150-"))
        (root / "appinfo").mkdir()
        (root / "appinfo" / "info.xml").write_text("<info><id>x</id></info>", encoding="utf-8")
        rc, out = run(root, "--base", "HEAD")
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)
        self.assertIn("no manifest page", out)

    def test_new_unreached_page_is_a_finding(self):
        root = tree(fragment=False)
        commit_base(root)
        frag = root / "src" / "manifest.d" / "10-reports.json"
        frag.parent.mkdir(parents=True, exist_ok=True)
        frag.write_text(json.dumps({"pages": [{"id": "Archive", "route": "/archive", "type": "custom"}]}), encoding="utf-8")
        rc, out = run(root, "--base", "HEAD")
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("new page:Archive (/archive)", out)
        self.assertIn("1 finding(s)", out)

    def test_new_reached_page_passes(self):
        root = tree(fragment=False)
        commit_base(root)
        frag = root / "src" / "manifest.d" / "10-reports.json"
        frag.parent.mkdir(parents=True, exist_ok=True)
        frag.write_text(json.dumps(FRAGMENT), encoding="utf-8")
        rc, out = run(root, "--base", "HEAD")
        self.assertEqual(rc, gate.EXIT_PASS, out)
        self.assertIn("base 6 of 6", out)

    def test_lost_coverage_is_a_finding(self):
        root = tree()
        commit_base(root)
        spec = root / "tests" / "e2e" / "all.spec.ts"
        spec.write_text(SPEC_ALL.replace("  await page.goto('/apps/demo/cases')\n", ""), encoding="utf-8")
        rc, out = run(root, "--base", "HEAD")
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("lost page:Cases", out)

    def test_inherited_unreached_surface_is_not_a_finding(self):
        root = tree(spec=None)
        commit_base(root)
        rc, out = run(root, "--base", "HEAD")
        self.assertEqual(rc, gate.EXIT_PASS, out)
        self.assertIn("0 of 7 surface(s)", out)

    def test_unreadable_base_is_an_error(self):
        rc, _ = run(tree(), "--base", "no-such-ref")
        self.assertEqual(rc, gate.EXIT_ERROR)


if __name__ == "__main__":
    unittest.main()
