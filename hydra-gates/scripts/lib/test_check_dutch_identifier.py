#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for gate-146's checker (check_dutch_identifier.py).

1. A Dutch identifier on an added line is reported with file and line.
2. A Dutch identifier that was already there at the base is not: the gate
   reads added lines only (ADR-020).
3. The exceptions of ADR-137 Decision 8 hold: ZGW names (`zaaktype`), legal
   terms (`cao`), and a frozen slug in `.dutch-identifier-allow`.
4. String literals are not identifiers: `t('app', 'Opslaan')` is gate-145's.
5. A Dutch comment is reported; one Dutch word in an English comment, quoted
   UI copy and a line inside an existing English block comment are not.
6. A change with no added line in scope exits 4 with `checked 0`, never 0.

Run: python3 scripts/lib/test_check_dutch_identifier.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_dutch_identifier.py")


def _git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


def _write(root, rel, content):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)


class DutchIdentifierTest(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        _git(self.root, "init", "-q")
        _git(self.root, "config", "user.email", "t@example.invalid")
        _git(self.root, "config", "user.name", "T")
        _write(self.root, "lib/Service/Legacy.php",
               "<?php\n/**\n * Reads cases.\n */\nclass Legacy {\n    private $klantNaam;\n}\n")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-q", "-m", "base")
        _git(self.root, "branch", "base")

    def tearDown(self):
        self._tmp.cleanup()

    def _change(self, files):
        for rel, content in files.items():
            _write(self.root, rel, content)
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-q", "-m", "change")

    def _run(self):
        proc = subprocess.run([sys.executable, CHECKER, self.root, "--base", "base"],
                              capture_output=True, text=True)
        return proc.returncode, proc.stdout

    def test_added_dutch_identifier_is_reported(self):
        self._change({"src/store/cases.js": "export function haalZakenOp() {}\nconst aantalBesluiten = 0\n"})
        rc, out = self._run()
        self.assertEqual(rc, 1, out)
        self.assertIn("WARN src/store/cases.js:2: identifier 'aantalBesluiten' (Dutch word(s): aantal)", out)
        self.assertNotIn("haalZakenOp", out)
        self.assertIn("checked 2 added line(s)", out)

    def test_existing_dutch_identifier_is_not_reported(self):
        self._change({"lib/Service/Legacy.php":
                      "<?php\n/**\n * Reads cases.\n */\nclass Legacy {\n    private $klantNaam;\n    private $count;\n}\n"})
        rc, out = self._run()
        self.assertEqual(rc, 0, out)
        self.assertNotIn("klantNaam", out)
        self.assertIn("checked 1 added line(s)", out)

    def test_decision_8_exceptions(self):
        _write(self.root, ".dutch-identifier-allow", "# frozen register slug\nvergadering\n")
        self._change({"lib/Service/Mapper.php": "<?php\n$zaaktype = $caoScale;\n$vergaderingSlug = 'x';\n"})
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_string_literals_are_not_identifiers(self):
        self._change({"src/a.js": "const label = t('app', 'Opslaan')\n"})
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_dutch_comment_is_reported(self):
        self._change({"src/a.js": "// Haal de klant op als het nummer niet bekend is\nconst x = 1\n"})
        rc, out = self._run()
        self.assertEqual(rc, 1, out)
        self.assertIn("WARN src/a.js:1: comment in Dutch", out)

    def test_english_comment_with_quoted_dutch_is_not_reported(self):
        self._change({"src/a.js": "// Board label \"Geen zaken voor deze klant\" maps to emptyText\n"
                                  "// Map a ZGW zaak to a case for 'voor' and 'tegen' votes\nconst x = 1\n"})
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_line_inside_existing_block_comment_is_comment(self):
        _write(self.root, "src/b.vue", "<!--\n Opens the dialog.\n-->\n<template><div /></template>\n")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-q", "-m", "more base")
        _git(self.root, "branch", "-f", "base")
        self._change({"src/b.vue": "<!--\n Opens the dialog.\n Shown on the Nieuw overleg page.\n-->\n<template><div /></template>\n"})
        rc, out = self._run()
        self.assertEqual(rc, 0, out)

    def test_no_added_line_in_scope_is_not_a_pass(self):
        self._change({"docs/readme.md": "Haal de klant op\n"})
        rc, out = self._run()
        self.assertEqual(rc, 4, out)
        self.assertIn("checked 0 added line(s)", out)


if __name__ == "__main__":
    unittest.main()
