#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for gate-147's checker (check_vue_hex_colour.py).

1. A hex colour in a `<style>` declaration and in a `<script>` string is a
   finding, named with file and line.
2. The four allowed places of ADR-137 Decision 3 pass: the brand cobalt and a
   Brand component, a `fixed-theme: <reason>` rule or block, a syntax
   highlighting rule or file, and the `var(--x, #fallback)` position (nested
   too). A `fixed-theme:` note with no reason exempts nothing.
3. Things that only look like hex pass: an id selector (`#add {`), a hex in a
   comment, a `#fff` in the template, a route hash.
4. No `.vue` file under src/ exits 4 with `checked 0`, never 0.

Run: python3 scripts/lib/test_check_vue_hex_colour.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_vue_hex_colour.py")


def _sfc(style="", script=""):
    return "<template>\n<div style=\"color: #fff\" />\n</template>\n<script>\n%s\n</script>\n<style scoped>\n%s\n</style>\n" % (script, style)


class VueHexColourTest(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, rel, content):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)

    def _run(self):
        proc = subprocess.run([sys.executable, CHECKER, self.root], capture_output=True, text=True)
        return proc.returncode, proc.stdout

    def test_style_and_script_hex_are_findings(self):
        self._write("src/A.vue", _sfc(style=".a {\n\tcolor: #0082c9;\n}\n$accent: #FFF;",
                                      script="export default { data: () => ({ c: '1px solid #ccc' }) }"))
        rc, out = self._run()
        self.assertEqual(rc, 1, out)
        self.assertIn("FINDING src/A.vue:5: #ccc in <script>", out)
        self.assertIn("FINDING src/A.vue:9: #0082c9 in <style>", out)
        self.assertIn("FINDING src/A.vue:11: #FFF in <style>", out)
        self.assertNotIn("#fff in", out)

    def test_var_fallback_is_allowed(self):
        self._write("src/A.vue", _sfc(
            style=".a { color: var(--color-main-text, #222); border-color: var(--a, var(--b, #ddd)); }\n"
                  ".b { background: var(--x, color-mix(in srgb, #000 10%, transparent)); }",
            script="const c = 'var(--color-border, #dbdbdb)'"))
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_hex_outside_var_fallback_in_same_line_is_found(self):
        self._write("src/A.vue", _sfc(style=".a { border: 1px solid #ccc; color: var(--x, #222); }"))
        rc, out = self._run()
        self.assertEqual(rc, 1, out)
        self.assertIn("#ccc", out)
        self.assertNotIn("#222", out)

    def test_brand_is_allowed(self):
        self._write("src/A.vue", _sfc(style=".a { color: #21468B; }"))
        self._write("src/components/BrandLogo.vue", _sfc(style=".a { color: #ff0000; }"))
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_fixed_theme_rule_and_block(self):
        self._write("src/Rule.vue", _sfc(style=".preview {\n\t/* fixed-theme: dark icon preview */\n\tbackground: #1b1b1b;\n}\n.other { color: #123456; }"))
        self._write("src/Block.vue", _sfc(style="/* fixed-theme: light and dark preview */\n.a { color: #fff; }\n.b { color: #000; }"))
        self._write("src/Script.vue", _sfc(script="// fixed-theme: preview swatch\nconst c = '#abcdef'\nconst d = '#fedcba'"))
        rc, out = self._run()
        self.assertEqual(rc, 1, out)
        self.assertIn("src/Rule.vue", out)
        self.assertIn("#123456", out)
        self.assertNotIn("#1b1b1b", out)
        self.assertNotIn("src/Block.vue", out)
        self.assertNotIn("#abcdef", out)
        self.assertIn("#fedcba", out)

    def test_fixed_theme_without_reason_exempts_nothing(self):
        self._write("src/A.vue", _sfc(style=".a {\n\t/* fixed-theme: */\n\tcolor: #1b1b1b;\n}"))
        rc, out = self._run()
        self.assertEqual(rc, 1, out)

    def test_syntax_highlighting_is_allowed(self):
        self._write("src/A.vue", _sfc(style=".code .hljs-keyword { color: #d73a49; }\n.token.string {\n\tcolor: #032f62;\n}"))
        self._write("src/components/SyntaxView.vue", _sfc(style=".a { color: #ff0000; }"))
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_lookalikes_pass(self):
        self._write("src/A.vue", _sfc(
            style="#add,\n#bed {\n\tcolor: var(--color-main-text);\n}\n/* old: #ff0000 */",
            script="// was #ff0000\nrouter.push('/cases#details')\nconst sel = '#app'"))
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_no_vue_file_is_not_a_pass(self):
        self._write("src/main.js", "const c = '#fff'\n")
        rc, out = self._run()
        self.assertEqual(rc, 4, out)
        self.assertIn("checked 0 .vue file(s)", out)


if __name__ == "__main__":
    unittest.main()
