#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 144 (check_portal_public_widgets.py).

Run: python3 scripts/lib/test_check_portal_public_widgets.py
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_portal_public_widgets as gate  # noqa: E402

LIBRARY_REGISTRATIONS = """
/**
 * registerDashboardWidget('doc-example', { public: true }) in a comment is not a registration.
 */
registerDashboardWidget('markdown', {
\trenderer: CnMarkdownWidget,
\tdefaultContent: { text: '', options: { public: false } },
\tpublic: true,
})
registerDashboardWidget('table', {
\trenderer: CnTableWidget,
\tdefaultContent: { public: true },
})
registerDashboardWidget("chart", { renderer: CnChart, public: false, displayName: 'a } brace' })
"""


def write(root: Path, rel: str, text: str):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def page(*keys):
    return json.dumps({"objects": [{"widgets": [{"widgetKey": k, "gridX": 0} for k in keys]}]}, indent=1)


def run(root: Path):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        rc = gate.check(root)
    return rc, out.getvalue()


class PortalPublicWidgetsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "app"
        self.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def portal(self, app_id="portaliq", library=True):
        write(self.root, "appinfo/info.xml", f"<info><id>{app_id}</id></info>")
        if library:
            write(self.root, "node_modules/@conduction/nextcloud-vue/src/components/registry.js",
                  LIBRARY_REGISTRATIONS)

    def test_registrations_read_only_the_entrys_own_public_property(self):
        found = gate.registrations(LIBRARY_REGISTRATIONS)
        self.assertEqual(found, {"markdown": True, "table": False, "chart": False})

    def test_public_placements_pass_with_a_census(self):
        self.portal()
        write(self.root, "lib/Settings/sites/demo.json", page("markdown", "markdown"))
        write(self.root, "lib/Repair/Seed.php", "<?php $w = ['widgetKey' => 'markdown'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_PASS, out)
        self.assertIn("checked 3 placement(s) of 1 widget key(s) in 2 file(s)", out)

    def test_a_non_public_or_unknown_key_is_a_finding_with_its_line(self):
        self.portal()
        write(self.root, "lib/Settings/sites/demo.json", page("markdown", "table", "secretWidget"))
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_FAIL, out)
        self.assertRegex(out, r"lib/Settings/sites/demo\.json:\d+: widgetKey 'table' is registered without public: true")
        self.assertIn("widgetKey 'secretWidget' is not registered", out)
        self.assertIn("FAIL: 2 finding(s): placements of 2 widget key(s) not registered public: secretWidget, table", out)

    def test_a_host_override_without_public_closes_a_library_public_key(self):
        self.portal()
        write(self.root, "src/registry.js", "registerDashboardWidget('markdown', { renderer: Mine })\n")
        write(self.root, "lib/Repair/Seed.php", "<?php ['widgetKey' => 'markdown'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_FAIL, out)

    def test_a_host_override_with_public_opens_a_key(self):
        self.portal()
        write(self.root, "src/registry.js", "registerDashboardWidget('hero', { renderer: Hero, public: true })\n")
        write(self.root, "lib/Repair/Seed.php", "<?php ['widgetKey' => 'hero'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_PASS, out)

    def test_a_mock_register_is_not_read(self):
        self.portal()
        mock = json.loads(page("Voorbeeld Widgetkey 1"))
        mock["x-openregister"] = {"type": "mock"}
        write(self.root, "lib/Settings/portaliq_mock_register.json", json.dumps(mock, indent=1))
        write(self.root, "lib/Settings/sites/demo.json", page("markdown"))
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_PASS, out)
        self.assertIn("in 1 file(s)", out)

    def test_schema_definitions_of_widgetkey_are_not_placements(self):
        self.portal()
        write(self.root, "lib/Settings/portaliq_register.json",
              json.dumps({"properties": {"widgetKey": {"type": "string"}}, "required": ["widgetKey"]}))
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE, out)

    def test_a_leaf_app_is_judged_on_its_portal_contribution_only(self):
        self.portal(app_id="pipelinq")
        write(self.root, "lib/Portal/PortalContributionProvider.php", "<?php ['widgetKey' => 'table'];")
        write(self.root, "lib/Service/Other.php", "<?php ['widgetKey' => 'secret'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_FAIL, out)
        self.assertIn("lib/Portal/PortalContributionProvider.php:1: widgetKey 'table'", out)
        self.assertNotIn("secret", out)

    def test_a_leaf_app_without_lib_portal_is_not_applicable(self):
        self.portal(app_id="pipelinq")
        write(self.root, "lib/Service/Other.php", "<?php ['widgetKey' => 'secret'];")
        rc, _ = run(self.root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_a_contribution_without_widget_keys_is_not_applicable_never_pass(self):
        self.portal(app_id="pipelinq")
        write(self.root, "lib/Portal/PortalContributionProvider.php", "<?php ['type' => 'collection'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE, out)

    def test_the_library_one_level_up_is_found(self):
        write(self.root, "appinfo/info.xml", "<info><id>portaliq</id></info>")
        write(self.root.parent, "node_modules/@conduction/nextcloud-vue/src/r.js", LIBRARY_REGISTRATIONS)
        write(self.root, "lib/Repair/Seed.php", "<?php ['widgetKey' => 'markdown'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_PASS, out)

    def test_without_the_library_an_unknown_key_is_wiring_not_a_pass(self):
        self.portal(library=False)
        write(self.root, "lib/Repair/Seed.php", "<?php ['widgetKey' => 'markdown'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_WIRING, out)
        self.assertIn("could not be judged", out)

    def test_without_the_library_a_host_registration_is_still_judged(self):
        self.portal(library=False)
        write(self.root, "src/registry.js", "registerDashboardWidget('nlSecret', { renderer: S })\n")
        write(self.root, "lib/Repair/Seed.php", "<?php ['widgetKey' => 'nlSecret']; ['widgetKey' => 'markdown'];")
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_FAIL, out)
        self.assertIn("FAIL: 1 finding(s)", out)
        self.assertIn("could not be judged", out)


if __name__ == "__main__":
    unittest.main()
