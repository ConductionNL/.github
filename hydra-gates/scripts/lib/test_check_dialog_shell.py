#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 125 (check_dialog_shell.py).

Run: python3 scripts/lib/test_check_dialog_shell.py
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_dialog_shell as gate  # noqa: E402

SHELL = """<template>
\t<CnDialog :name="t('app', 'Delete')" @closing="$emit('close')">
\t\t<p>{{ t('app', 'Sure?') }}</p>
\t\t<template #actions>
\t\t\t<NcButton @click="$emit('close')">Cancel</NcButton>
\t\t</template>
\t</CnDialog>
</template>
<script>
/** Uses <NcDialog> in prose only. */
export default { name: 'DeleteDialog' }
</script>
"""

MOUNTS_MULTILINE = """<template>
\t<NcDialog
\t\t:open="open"
\t\tname="Delete">
\t\t<p>x</p>
\t</NcDialog>
</template>
"""


class CheckText(unittest.TestCase):
    def test_a_dialog_on_the_shell_passes(self):
        self.assertEqual(gate.check_text("src/dialogs/A.vue", SHELL), ([], False))

    def test_a_multiline_ncdialog_is_a_finding_with_its_line(self):
        found, _ = gate.check_text("src/dialogs/A.vue", MOUNTS_MULTILINE)
        self.assertEqual(len(found), 1)
        self.assertIn("src/dialogs/A.vue:2: mounts <NcDialog> directly", found[0])

    def test_ncmodal_is_a_finding(self):
        found, _ = gate.check_text("src/modals/M.vue", "<template>\n<NcModal @close=\"x\"><div /></NcModal>\n</template>\n")
        self.assertIn("mounts <NcModal> directly", found[0])

    def test_names_that_only_start_alike_are_not_mounts(self):
        text = "<template>\n<CnDialog name=\"a\"><NcDialogButton /><NcModalX /><NcAppSettingsDialog /></CnDialog>\n</template>\n"
        self.assertEqual(gate.check_text("src/dialogs/A.vue", text), ([], False))

    def test_a_commented_out_mount_is_not_a_finding(self):
        text = "<template>\n<!-- <NcDialog name=\"old\"> -->\n<CnDialog name=\"a\" />\n</template>\n"
        self.assertEqual(gate.check_text("src/dialogs/A.vue", text), ([], False))

    def test_hiding_the_header_name_is_a_finding(self):
        text = SHELL + "<style scoped>\n:deep(.modal-header__name) { display: none; }\n</style>\n"
        found, _ = gate.check_text("src/dialogs/A.vue", text)
        self.assertEqual(len(found), 1)
        self.assertIn("styles .modal-header__name", found[0])
        self.assertIn(":14:", found[0])

    def test_a_css_comment_naming_the_header_is_not_a_finding(self):
        text = SHELL + "<style>\n/* was .modal-header__name */\n.cn-x { color: red; }\n</style>\n"
        self.assertEqual(gate.check_text("src/dialogs/A.vue", text), ([], False))

    def test_a_longer_class_name_is_not_the_header(self):
        text = SHELL + "<style>\n.modal-header__name-extra { color: red; }\n</style>\n"
        self.assertEqual(gate.check_text("src/dialogs/A.vue", text), ([], False))

    def test_an_exclusion_with_a_reason_excludes_the_file(self):
        text = "<template>\n<NcModal><div /></NcModal>\n</template>\n<script>\n/**\n * @dialog-shell exclude a positioned panel, not a dialog\n */\nexport default {}\n</script>\n"
        self.assertEqual(gate.check_text("src/modals/Panel.vue", text), ([], True))

    def test_an_exclusion_in_a_template_comment_counts(self):
        text = "<template>\n<!-- @dialog-shell exclude full-screen viewer with its own toolbar -->\n<NcModal><div /></NcModal>\n</template>\n"
        self.assertEqual(gate.check_text("src/modals/V.vue", text), ([], True))

    def test_a_bare_exclusion_is_a_finding(self):
        for marker in ("// @dialog-shell exclude", "/* @dialog-shell exclude */", "<!-- @dialog-shell exclude - -->"):
            with self.subTest(marker=marker):
                text = f"<template>\n<NcModal />\n</template>\n<script>\n{marker}\n</script>\n"
                found, excluded = gate.check_text("src/modals/V.vue", text)
                self.assertFalse(excluded)
                self.assertEqual(len(found), 1)
                self.assertIn("carries no reason", found[0])


class Main(unittest.TestCase):
    def _run(self, files):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = gate.main(["check_dialog_shell.py", *files])
        return rc, out.getvalue()

    def test_no_files_is_not_applicable(self):
        rc, out = self._run([])
        self.assertEqual(rc, 4)

    def test_census_and_fail_summary(self):
        with tempfile.TemporaryDirectory() as d:
            ok = Path(d, "Ok.vue")
            ok.write_text(SHELL)
            bad = Path(d, "Bad.vue")
            bad.write_text(MOUNTS_MULTILINE)
            rc, out = self._run([str(ok)])
            self.assertEqual(rc, 0)
            self.assertIn("[gate-125] dialog-shell: checked 1 dialog file(s), 0 excluded with a reason", out)
            rc, out = self._run([str(ok), str(bad)])
            self.assertEqual(rc, 1)
            self.assertIn("[gate-125] dialog-shell: FAIL: 1 finding(s) in 2 dialog file(s)", out)
            self.assertIn(f"  {bad}:2: mounts <NcDialog> directly", out)


if __name__ == "__main__":
    unittest.main()
