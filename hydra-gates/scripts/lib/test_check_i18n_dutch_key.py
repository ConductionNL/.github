#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for gate-145's checker (check_i18n_dutch_key.py).

1. A Dutch t() key fails and is named with its file and line.
2. n() plural keys and PHP ->t() keys are read too.
3. A Dutch user-visible manifest string fails; a data binding does not.
4. Words that are Dutch AND English ("Taken by", "Met", "Over budget",
   "NL or DE") pass. A raw dictionary match would fail them.
5. Placeholders are not words: "{zaak}" in an English key passes.
6. A tree with no key at all exits 4 with `checked 0 key(s)`, never 0.
7. Compiled bundles under js/ and vendor/ are not read.

Run: python3 scripts/lib/test_check_i18n_dutch_key.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_i18n_dutch_key.py")


def _write(root, rel, content):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content if isinstance(content, str) else json.dumps(content))


def _run(root):
    proc = subprocess.run([sys.executable, CHECKER, root], capture_output=True, text=True)
    return proc.returncode, proc.stdout


class DutchKeyTest(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_dutch_t_key_fails_and_is_named(self):
        _write(self.root, "src/views/List.vue", "<template>\n<h2>{{ t('app', 'Besluiten') }}</h2>\n</template>\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL src/views/List.vue:2: Dutch key 'Besluiten'", out)
        self.assertIn("checked 1 key(s)", out)

    def test_app_name_variable_and_translate_alias(self):
        _write(self.root, "src/a.js", "translate(APP_ID, 'Geen resultaten gevonden')\nt(appName, 'No results found')\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 1, out)
        self.assertIn("Geen resultaten gevonden", out)
        self.assertNotIn("No results found'", out)
        self.assertIn("checked 2 key(s)", out)

    def test_plural_and_php_keys_are_read(self):
        _write(self.root, "src/a.ts", "n('app', '%n zaak', '%n zaken', count)\n")
        _write(self.root, "lib/Service/Mail.php", "<?php\n$this->l10n->t('Wilt u uw afspraak annuleren?');\n$this->l10n->n('%n file', '%n files', 2);\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 1, out)
        self.assertIn("'%n zaak'", out)
        self.assertIn("'%n zaken'", out)
        self.assertIn("lib/Service/Mail.php:2", out)
        self.assertIn("checked 5 key(s)", out)

    def test_manifest_strings_are_keys(self):
        _write(self.root, "src/manifest.json", {
            "menu": [{"id": "decisions", "label": "Besluiten"}],
            "pages": [{"id": "cases", "title": "Cases", "config": {"source": {"label": "zaken"}}}],
        })
        rc, out = _run(self.root)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAIL src/manifest.json: Dutch key 'Besluiten'", out)
        self.assertNotIn("'zaken'", out)

    def test_words_that_are_also_english_pass(self):
        _write(self.root, "src/a.js", "\n".join([
            "t('app', 'Taken by {name}')",
            "t('app', 'Met')",
            "t('app', 'Over budget')",
            "t('app', 'A VAT number starts with NL or DE.')",
            "t('app', 'De-duplicate items')",
            "t('app', 'Open the agenda')",
        ]) + "\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 6 key(s)", out)

    def test_placeholders_are_not_words(self):
        _write(self.root, "src/a.js", "t('app', 'Open {zaak} in a new tab')\nt('app', 'Linked to %s', [x])\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 0, out)

    def test_template_literal_with_interpolation_is_not_a_key(self):
        _write(self.root, "src/a.js", "t('app', `Besluit ${id}`)\nt('app', 'Save')\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 1 key(s)", out)

    def test_nothing_to_read_is_not_a_pass(self):
        _write(self.root, "src/a.js", "export const x = 1\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 4, out)
        self.assertIn("checked 0 key(s)", out)

    def test_compiled_and_vendored_code_is_not_read(self):
        _write(self.root, "src/dist/bundle.js", "t('app', 'Besluiten')\n")
        _write(self.root, "src/vendor/lib.js", "t('app', 'Opslaan')\n")
        _write(self.root, "src/a.js", "t('app', 'Save')\n")
        rc, out = _run(self.root)
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 1 key(s)", out)


if __name__ == "__main__":
    unittest.main()
