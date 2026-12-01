#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 143 (check_portal_no_react.py).

Run: python3 scripts/lib/test_check_portal_no_react.py
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_portal_no_react as gate  # noqa: E402


def make_app(root: Path, app_id="portaliq", files=None, package=None):
    (root / "appinfo").mkdir(parents=True)
    (root / "appinfo" / "info.xml").write_text(f"<?xml version=\"1.0\"?>\n<info><id>{app_id}</id></info>\n")
    for rel, text in (files or {}).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    if package is not None:
        (root / "package.json").write_text(json.dumps(package))


def run(root: Path):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        rc = gate.check(root)
    return rc, out.getvalue()


class PortalNoReactTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_a_clean_portal_passes_and_prints_its_census(self):
        make_app(self.root, files={"src/main.js": "", "src/App.vue": ""},
                 package={"dependencies": {"@conduction/nextcloud-vue": "^2", "@utrecht/button-css": "4"}})
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_PASS, out)
        self.assertIn("checked 2 file(s) under src/ and 2 package(s)", out)

    def test_a_jsx_or_tsx_file_under_src_fails(self):
        make_app(self.root, files={"src/site/Hero.jsx": "", "src/site/Card.tsx": "", "src/ok.ts": ""})
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_FAIL, out)
        self.assertIn("src/site/Hero.jsx", out)
        self.assertIn("src/site/Card.tsx", out)
        self.assertIn("FAIL: 2 finding(s)", out)

    def test_a_react_package_fails_in_every_dependency_section(self):
        make_app(self.root, files={"src/main.js": ""}, package={
            "dependencies": {"@utrecht/component-library-react": "1"},
            "devDependencies": {"react": "18"},
            "peerDependencies": {"react-dom": "18"},
        })
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_FAIL, out)
        self.assertIn("dependencies.@utrecht/component-library-react", out)
        self.assertIn("devDependencies.react ", out)
        self.assertIn("peerDependencies.react-dom", out)

    def test_names_that_only_look_like_react_pass(self):
        for name in ("@gemeente-denhaag/card", "@utrecht/button-css", "reactive-store", "preact", "@x/react-ish-css"):
            self.assertFalse(gate.is_react_package(name), name)
        for name in ("react", "react-dom", "@utrecht/component-library-react", "@gemeente-denhaag/x-react"):
            self.assertTrue(gate.is_react_package(name), name)

    def test_node_modules_and_build_output_are_not_source(self):
        make_app(self.root, files={"src/main.js": "", "src/node_modules/x/a.jsx": "", "src/dist/b.tsx": ""})
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_PASS, out)

    def test_another_app_is_not_applicable_even_with_react(self):
        make_app(self.root, app_id="pipelinq", files={"src/a.tsx": ""}, package={"dependencies": {"react": "18"}})
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE, out)

    def test_no_info_xml_is_not_applicable(self):
        (self.root / "src").mkdir()
        (self.root / "src" / "a.jsx").write_text("")
        rc, _ = run(self.root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_a_portal_with_nothing_to_read_is_not_applicable_never_pass(self):
        make_app(self.root)
        rc, out = run(self.root)
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE, out)

    def test_an_unreadable_package_json_is_an_error_not_a_pass(self):
        make_app(self.root, files={"src/main.js": "", "package.json": "{nope"})
        rc, _ = run(self.root)
        self.assertEqual(rc, gate.EXIT_ERROR)


if __name__ == "__main__":
    unittest.main()
