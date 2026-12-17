#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for the gate-24 presence precondition (check_leaf_bundle_entry.py).

Run: python3 scripts/lib/test_check_leaf_bundle_entry.py
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_leaf_bundle_entry as gate  # noqa: E402

INFO = "<?xml version=\"1.0\"?>\n<info><id>demo</id></info>\n"
RENDER_LEAF = (
    "<?php\nnamespace OCA\\Demo\\Listener;\nclass RegisterLeaf {\n"
    "    public function build() {\n"
    "        return new LeafDescriptor(\n"
    "            kinds: [LeafDescriptor::KIND_RENDER_SURFACE],\n"
    "            rendering: new LeafRendering(surfaces: ['detail']),\n"
    "        );\n    }\n}\n"
)
DATA_LEAF = (
    "<?php\nclass RegisterLeaf {\n    public function build() {\n"
    "        return new LeafDescriptor(kinds: [LeafDescriptor::KIND_DATA_SOURCE]);\n    }\n}\n"
)
WEBPACK_ENTRY = (
    "const appId = 'demo'\nmodule.exports = { entry: {\n"
    "\tmain: { import: './src/main.js', filename: appId + '-main.js' },\n"
    "\tleaves: { import: './src/leaves.js', filename: appId + '-leaves.js' },\n} }\n"
)
WEBPACK_FILENAME_ONLY = (
    "module.exports = { entry: {\n"
    "\tclientLeaf: { import: './src/leaves.js', filename: 'demo-leaves.js' },\n} }\n"
)
WEBPACK_MAIN_ONLY = (
    "const appId = 'demo'\nmodule.exports = { entry: {\n"
    "\tmain: { import: './src/main.js', filename: appId + '-main.js' },\n} }\n"
)
WEBPACK_COMMENTED = (
    "const appId = 'demo'\nmodule.exports = { entry: {\n"
    "\tmain: { import: './src/main.js', filename: appId + '-main.js' },\n"
    "\t// TODO add leaves: { import: './src/leaves.js', filename: appId + '-leaves.js' },\n} }\n"
)


def tree(files: dict) -> Path:
    root = Path(tempfile.mkdtemp(prefix="gate24-pre-"))
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def run(root: Path) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = gate.main(["check_leaf_bundle_entry.py", str(root)])
    return rc, buf.getvalue()


LEAF = "lib/Listener/RegisterLeaf.php"


class LeafBundleEntryTest(unittest.TestCase):

    def test_render_leaf_without_leaves_entry_is_a_finding(self):
        rc, out = run(tree({"appinfo/info.xml": INFO, LEAF: RENDER_LEAF, "webpack.config.js": WEBPACK_MAIN_ONLY}))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn(LEAF, out)
        self.assertIn("js/demo-leaves.js", out)
        self.assertIn("1 finding(s)", out)

    def test_render_leaf_with_leaves_entry_passes(self):
        rc, out = run(tree({"appinfo/info.xml": INFO, LEAF: RENDER_LEAF, "webpack.config.js": WEBPACK_ENTRY}))
        self.assertEqual(rc, gate.EXIT_PASS)
        self.assertIn("0 finding(s)", out)

    def test_output_filename_alone_counts_as_the_bundle(self):
        rc, _ = run(tree({"appinfo/info.xml": INFO, LEAF: RENDER_LEAF, "webpack.config.js": WEBPACK_FILENAME_ONLY}))
        self.assertEqual(rc, gate.EXIT_PASS)

    def test_committed_bundle_counts(self):
        rc, _ = run(tree({"appinfo/info.xml": INFO, LEAF: RENDER_LEAF, "js/demo-leaves.js": "/* built */"}))
        self.assertEqual(rc, gate.EXIT_PASS)

    def test_no_webpack_config_is_a_finding(self):
        rc, out = run(tree({"appinfo/info.xml": INFO, LEAF: RENDER_LEAF}))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn(LEAF, out)

    def test_a_commented_out_entry_is_not_an_entry(self):
        rc, _ = run(tree({"appinfo/info.xml": INFO, LEAF: RENDER_LEAF, "webpack.config.js": WEBPACK_COMMENTED}))
        self.assertEqual(rc, gate.EXIT_FAIL)

    def test_render_mode_alone_marks_a_render_surface(self):
        php = "<?php\nclass L {\n    public function b() {\n        return new LeafDescriptor(id: 'x', renderMode: 'mount');\n    }\n}\n"
        rc, _ = run(tree({"appinfo/info.xml": INFO, LEAF: php}))
        self.assertEqual(rc, gate.EXIT_FAIL)

    def test_data_only_leaf_is_not_applicable(self):
        rc, out = run(tree({"appinfo/info.xml": INFO, LEAF: DATA_LEAF}))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)
        self.assertIn("no LeafDescriptor", out)

    def test_descriptor_named_only_in_a_comment_is_not_a_leaf(self):
        php = "<?php\n// one day: new LeafDescriptor(kinds: [LeafDescriptor::KIND_RENDER_SURFACE]);\nclass L {}\n"
        rc, _ = run(tree({"appinfo/info.xml": INFO, LEAF: php}))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_no_lib_is_not_applicable(self):
        rc, _ = run(tree({"appinfo/info.xml": INFO}))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)


if __name__ == "__main__":
    unittest.main()
