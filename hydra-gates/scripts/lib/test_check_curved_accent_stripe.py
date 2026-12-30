#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 153 (check_curved_accent_stripe.py).

Run: python3 scripts/lib/test_check_curved_accent_stripe.py
"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_curved_accent_stripe as gate  # noqa: E402


def found(css, path="css/app.css"):
    return [(ln, sel, msg) for ln, sel, msg, _ in gate.check_text(path, css)]


class Stripes(unittest.TestCase):
    def test_a_left_border_on_a_rounded_card_is_a_finding_with_file_line_and_selector(self):
        css = ".card {\n  border-radius: 12px;\n  border-left: 4px solid var(--color-error);\n}\n"
        out = found(css)
        self.assertEqual(len(out), 1)
        ln, sel, msg = out[0]
        self.assertEqual((ln, sel), (3, ".card"))
        self.assertIn("border-left 4px on the left side, under a corner radius of 12px", msg)

    def test_border_inline_start_counts_as_the_left_edge(self):
        css = ".x { border-radius: 8px; border-inline-start: 3px solid #c00; }"
        self.assertEqual(len(found(css)), 1)

    def test_a_one_axis_inset_box_shadow_is_a_stripe(self):
        css = ".row { border-radius: 12px; box-shadow: inset 4px 0 0 0 var(--color-error); }"
        out = found(css)
        self.assertEqual(len(out), 1)
        self.assertIn("box-shadow 4px on the left side", out[0][2])

    def test_a_bem_modifier_inherits_the_radius_of_its_base_class(self):
        css = ".x__card { border-radius: 10px; }\n.x__card--overdue { border-left: 4px solid var(--color-error); }\n"
        out = found(css)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0][1], ".x__card--overdue")

    def test_a_variable_radius_counts_as_large(self):
        css = ".x { border-radius: var(--border-radius-large); border-left: 6px solid var(--color-primary-element); }"
        self.assertIn("a variable", found(css)[0][2])

    def test_a_vue_style_block_reports_the_line_in_the_file(self):
        vue = "<template><div class=\"c\" /></template>\n<style scoped>\n.c {\n  border-radius: 12px;\n  border-left: 4px solid red;\n}\n</style>\n"
        out = found(vue, "src/A.vue")
        self.assertEqual(out[0][0], 5)

    def test_a_nested_scss_modifier_is_resolved_against_its_parent(self):
        scss = ".card {\n  border-radius: 12px;\n  &--warn { border-left: 4px solid orange; }\n}\n"
        out = found(scss, "src/a.scss")
        self.assertEqual(out[0][1], ".card--warn")


class Passes(unittest.TestCase):
    def test_the_adr100_before_bar_passes(self):
        css = (".card { position: relative; border-radius: 12px; }\n"
               ".card::before { content: ''; position: absolute; inset-block: 12px; left: 0; width: 4px; background: var(--color-error); }\n")
        self.assertEqual(found(css), [])

    def test_the_story_recipe_with_a_border_on_the_modifier_pseudo_element_passes(self):
        css = (".card { position: relative; border-radius: var(--border-radius-large); }\n"
               ".card--overdue::before { content: ''; position: absolute; inset-inline-start: 0;"
               " inset-block: var(--border-radius-large); border-inline-start: 4px solid var(--color-error); }\n")
        self.assertEqual(found(css), [])

    def test_a_1px_neutral_divider_passes(self):
        css = ".x { border-radius: 12px; border-bottom: 1px solid var(--color-border); }"
        self.assertEqual(found(css), [])

    def test_a_neutral_colour_passes_even_when_wider(self):
        css = ".x { border-radius: 12px; border-left: 2px solid var(--color-border-dark); }"
        self.assertEqual(found(css), [])

    def test_a_tab_underline_on_a_square_tab_passes(self):
        css = ".tab--active { border-bottom: 3px solid var(--color-primary-element); }"
        self.assertEqual(found(css), [])

    def test_a_stripe_as_wide_as_the_radius_passes(self):
        css = ".x { border-radius: 4px; border-left: 4px solid red; }"
        self.assertEqual(found(css), [])

    def test_a_radius_only_on_the_other_side_passes(self):
        css = ".x { border-radius: 0 12px 12px 0; border-left: 4px solid red; }"
        self.assertEqual(found(css), [])

    def test_a_commented_out_stripe_passes(self):
        css = ".x { border-radius: 12px; /* border-left: 4px solid red; */ }"
        self.assertEqual(found(css), [])

    def test_a_blurred_inset_shadow_passes(self):
        css = ".x { border-radius: 12px; box-shadow: inset 0 2px 4px rgba(0,0,0,.2); }"
        self.assertEqual(found(css), [])


class DiffScope(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        self.cwd = os.getcwd()
        os.chdir(self.repo)
        for args in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"]):
            subprocess.run(["git", *args], check=True)

    def tearDown(self):
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def commit(self, name, text):
        Path(name).write_text(text)
        subprocess.run(["git", "add", name], check=True)
        subprocess.run(["git", "commit", "-qm", name], check=True)
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def run_gate(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = gate.main(list(args))
        return rc, buf.getvalue()

    def test_a_stripe_on_an_untouched_line_is_inherited_and_does_not_fail(self):
        old = ".old { border-radius: 12px;\n border-left: 4px solid red; }\n"
        base = self.commit("a.css", old)
        self.commit("a.css", old + ".new { color: red; }\n")
        rc, out = self.run_gate("--base", base, "a.css")
        self.assertEqual(rc, 0, out)
        self.assertIn("(INHERITED, does not count)", out)
        self.assertIn("1 curved stripe(s): 0 new, 1 inherited", out)

    def test_a_stripe_the_change_adds_fails(self):
        base = self.commit("a.css", ".c { border-radius: 12px; }\n")
        self.commit("a.css", ".c { border-radius: 12px; }\n.c { color: red; }\n.d { border-radius: 8px;\n border-left: 4px solid red; }\n")
        rc, out = self.run_gate("--base", base, "a.css")
        self.assertEqual(rc, 1, out)
        self.assertIn("a.css:4: .d: border-left 4px", out)
        self.assertIn("FAIL: 1 finding(s)", out)

    def test_without_a_base_every_finding_counts(self):
        self.commit("a.css", ".c { border-radius: 12px; border-left: 4px solid red; }\n")
        rc, out = self.run_gate("a.css")
        self.assertEqual(rc, 1, out)

    def test_an_unreadable_file_is_not_a_pass(self):
        rc, out = self.run_gate("missing.css")
        self.assertEqual(rc, 2, out)


if __name__ == "__main__":
    unittest.main()
