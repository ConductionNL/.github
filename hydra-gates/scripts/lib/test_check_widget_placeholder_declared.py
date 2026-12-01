#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for gate-131's checker (check_widget_placeholder_declared.py).

  1. A widget class with no getPlaceholder() is a finding that names its file.
  2. A widget class that declares it is clean.
  3. A method inherited from an abstract parent counts, and the abstract parent
     is not judged itself.
  4. A parent that implements the interface makes its subclass a widget, so a
     subclass with no placeholder anywhere is a finding.
  5. A method from a trait counts.
  6. A class in lib/Dashboard that is not a widget (a registrar, a helper) is
     not judged.
  7. A mention in a comment or string is not a declaration.
  8. An interface imported under an alias still resolves to OCP\\Dashboard.
  9. No lib/Dashboard, or one with no widget class, exits 4 (NOT APPLICABLE).
 10. `Foo::class` in a body is not read as a class declaration.

Run: python3 scripts/lib/test_check_widget_placeholder_declared.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_widget_placeholder_declared.py")

HEAD = "<?php\n\nnamespace OCA\\Leaf\\Dashboard;\n\n"


class WidgetPlaceholderDeclaredTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_checker(self):
        proc = subprocess.run(
            [sys.executable, CHECKER, self.root],
            capture_output=True, text=True, check=False,
        )
        return proc.returncode, proc.stdout

    def test_missing_placeholder_is_a_finding(self):
        self.write("lib/Dashboard/CountWidget.php", HEAD
                   + "use OCP\\Dashboard\\IWidget;\n\n"
                   + "class CountWidget implements IWidget {\n"
                   + "\tpublic function getId(): string { return 'count'; }\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 1, out)
        self.assertIn("lib/Dashboard/CountWidget.php", out)
        self.assertIn("checked 1 widget class(es)", out)
        self.assertIn("FAIL: 1 finding(s)", out)

    def test_declared_placeholder_is_clean(self):
        self.write("lib/Dashboard/CountWidget.php", HEAD
                   + "use OCP\\Dashboard\\IAPIWidgetV2;\n\n"
                   + "class CountWidget implements IAPIWidgetV2 {\n"
                   + "\tpublic function getPlaceholder(): string { return 'counter'; }\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 0, out)
        self.assertIn("1 declare a placeholder, 0 do not", out)

    def test_inherited_from_abstract_parent(self):
        self.write("lib/Dashboard/BaseWidget.php", HEAD
                   + "use OCP\\Dashboard\\IWidget;\n\n"
                   + "abstract class BaseWidget implements IWidget {\n"
                   + "\tpublic function getPlaceholder(): array { return ['shape' => 'tiles', 'count' => 4]; }\n}\n")
        self.write("lib/Dashboard/TileWidget.php", HEAD
                   + "class TileWidget extends BaseWidget {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 1 widget class(es)", out)

    def test_parent_makes_subclass_a_widget(self):
        self.write("lib/Dashboard/BaseWidget.php", HEAD
                   + "use OCP\\Dashboard\\IConditionalWidget;\n\n"
                   + "abstract class BaseWidget implements IConditionalWidget {\n}\n")
        self.write("lib/Dashboard/ListWidget.php", HEAD
                   + "final class ListWidget extends BaseWidget {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 1, out)
        self.assertIn("ListWidget.php", out)
        self.assertNotIn("BaseWidget.php:", out)

    def test_parent_outside_dashboard_is_read(self):
        self.write("lib/Widget/Base.php", "<?php\n\nnamespace OCA\\Leaf\\Widget;\n\n"
                   + "use OCP\\Dashboard\\IWidget;\n\n"
                   + "abstract class Base implements IWidget {\n"
                   + "\tpublic function getPlaceholder(): string { return 'lines'; }\n}\n")
        self.write("lib/Dashboard/NoteWidget.php", HEAD
                   + "use OCA\\Leaf\\Widget\\Base;\n\nclass NoteWidget extends Base {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 1 widget class(es)", out)

    def test_trait_method_counts(self):
        self.write("lib/Dashboard/RowsPlaceholder.php", HEAD
                   + "trait RowsPlaceholder {\n"
                   + "\tpublic function getPlaceholder(): string { return 'rows'; }\n}\n")
        self.write("lib/Dashboard/FeedWidget.php", HEAD
                   + "use OCP\\Dashboard\\IWidget;\n\n"
                   + "class FeedWidget implements IWidget {\n\tuse RowsPlaceholder;\n"
                   + "\tpublic function load(): void { $f = function () { return 1; }; }\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 0, out)

    def test_non_widget_class_is_not_judged(self):
        self.write("lib/Dashboard/DashboardRegistrar.php", HEAD
                   + "class DashboardRegistrar {\n"
                   + "\tpublic function register(): array { return [CountWidget::class]; }\n}\n")
        self.write("lib/Dashboard/CountWidget.php", HEAD
                   + "use OCP\\Dashboard\\IWidget;\n\n"
                   + "class CountWidget implements IWidget {\n"
                   + "\tpublic function getPlaceholder(): string { return 'counter'; }\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 1 widget class(es)", out)

    def test_comment_or_string_is_not_a_declaration(self):
        self.write("lib/Dashboard/CountWidget.php", HEAD
                   + "use OCP\\Dashboard\\IWidget;\n\n"
                   + "class CountWidget implements IWidget {\n"
                   + "\t// public function getPlaceholder(): string\n"
                   + "\tpublic function getTitle(): string { return 'function getPlaceholder()'; }\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 1, out)

    def test_aliased_interface_resolves(self):
        self.write("lib/Dashboard/CountWidget.php", HEAD
                   + "use OCP\\Dashboard\\IWidget as NcWidget;\n\n"
                   + "class CountWidget implements NcWidget {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 1, out)
        self.assertIn("CountWidget.php", out)

    def test_fully_qualified_interface_resolves(self):
        self.write("lib/Dashboard/CountWidget.php", HEAD
                   + "class CountWidget implements \\OCP\\Dashboard\\IReloadableWidget {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 1, out)

    def test_no_dashboard_dir_is_not_applicable(self):
        self.write("lib/Service/Thing.php", "<?php\nclass Thing {}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 4, out)
        self.assertIn("no lib/Dashboard", out)

    def test_dashboard_without_widget_is_not_applicable(self):
        self.write("lib/Dashboard/DashboardRegistrar.php", HEAD
                   + "class DashboardRegistrar {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 4, out)
        self.assertNotIn("checked", out)

    def test_non_ocp_interface_is_not_a_widget(self):
        self.write("lib/Dashboard/Thing.php", HEAD
                   + "use OCA\\Leaf\\Contract\\IWidget;\n\nclass Thing implements IWidget {\n}\n")
        rc, out = self.run_checker()
        self.assertEqual(rc, 4, out)


if __name__ == "__main__":
    unittest.main()
