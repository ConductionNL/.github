#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_spec_change_references (gate-152).

Run: python3 scripts/lib/test_check_spec_change_references.py
Each relaxation (another repo's change, a placeholder) is paired with the
reference it must still report.
"""
from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_spec_change_references as g  # noqa: E402


def _tree(files: dict[str, str], dirs: tuple[str, ...] = ()) -> tempfile.TemporaryDirectory:
    t = tempfile.TemporaryDirectory()
    for rel, body in files.items():
        p = Path(t.name) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    for d in dirs:
        (Path(t.name) / d).mkdir(parents=True, exist_ok=True)
    return t


def _findings(spec: str, dirs: tuple[str, ...] = (), roadmap: str | None = None) -> list[str]:
    files = {"openspec/specs/cap/spec.md": spec}
    if roadmap is not None:
        files["openspec/ROADMAP.md"] = roadmap
    with _tree(files, dirs) as root:
        return g.scan(root)[0]


ACTIVE = ("openspec/changes/add-thing",)
ARCHIVED = ("openspec/changes/archive/2026-06-14-old-thing",)


class Resolution(unittest.TestCase):
    def test_active_change_resolves(self):
        self.assertEqual(_findings("See `openspec/changes/add-thing/proposal.md`.\n", ACTIVE), [])

    def test_archived_change_by_its_original_name_resolves(self):
        self.assertEqual(_findings("Built by changes/old-thing.\n", ARCHIVED), [])

    def test_archive_path_resolves(self):
        self.assertEqual(_findings("`openspec/changes/archive/2026-06-14-old-thing/`\n", ARCHIVED), [])

    def test_legacy_openspec_archive_resolves(self):
        self.assertEqual(_findings("changes/legacy\n", ("openspec/archive/legacy",)), [])

    def test_relative_link_resolves(self):
        self.assertEqual(_findings("[x](../../changes/add-thing/)\n", ACTIVE), [])

    def test_missing_change_is_reported_with_file_and_line(self):
        f = _findings("intro\nSee `openspec/changes/ghost-change/design.md`.\n", ACTIVE)
        self.assertEqual(len(f), 1, f)
        self.assertIn("openspec/specs/cap/spec.md:2:", f[0])
        self.assertIn("openspec/changes/ghost-change", f[0])

    def test_missing_relative_link_is_reported(self):
        self.assertEqual(len(_findings("[x](../../changes/ghost/)\n", ACTIVE)), 1)

    def test_archive_form_naming_an_active_change_is_reported(self):
        # `changes/archive/<name>` claims the change was archived.
        f = _findings("changes/archive/add-thing\n", ACTIVE)
        self.assertEqual(len(f), 1, f)
        self.assertIn("archived change", f[0])

    def test_trailing_full_stop_is_not_part_of_the_slug(self):
        self.assertEqual(_findings("Done in changes/add-thing.\n", ACTIVE), [])

    def test_roadmap_is_read(self):
        f = _findings("# Cap\n", ACTIVE, roadmap="- changes/ghost: next\n")
        self.assertEqual(len(f), 1, f)
        self.assertIn("openspec/ROADMAP.md:1:", f[0])

    def test_nested_spec_files_are_read(self):
        with _tree({"openspec/specs/cap/sub/notes.md": "changes/ghost\n"}) as root:
            self.assertEqual(len(g.scan(root)[0]), 1)


class NotLocalReferences(unittest.TestCase):
    def test_another_repo_path_is_skipped_but_local_one_is_not(self):
        self.assertEqual(_findings("`openregister/openspec/changes/geo-kaart/`\n"), [])
        self.assertEqual(len(_findings("`openspec/changes/geo-kaart/`\n")), 1)

    def test_url_is_skipped(self):
        self.assertEqual(_findings(
            "https://github.com/ConductionNL/hydra/tree/main/openspec/changes/x-y\n"), [])

    def test_repo_name_before_reference_is_skipped(self):
        self.assertEqual(_findings("Implements hydra `openspec/changes/woo-journey/specs`.\n"), [])

    def test_ordinary_word_before_reference_is_not_skipped(self):
        self.assertEqual(len(_findings("Implements `openspec/changes/woo-journey/specs`.\n")), 1)

    def test_placeholders_are_skipped(self):
        for text in ("`openspec/changes/<change>/tasks.md`",
                     "`openspec/changes/{name}/tasks.md`",
                     "`openspec/changes/archive/<date>-<change>/`",
                     "changes/*/specs"):
            with self.subTest(text=text):
                self.assertEqual(_findings(text + "\n"), [])

    def test_partial_placeholder_is_skipped(self):
        self.assertEqual(_findings("`openspec/changes/add-<feature>/`\n"), [])

    def test_bare_archive_directory_is_not_a_reference(self):
        self.assertEqual(_findings("moved to changes/archive when done\n"), [])

    def test_word_ending_in_changes_is_not_a_reference(self):
        self.assertEqual(_findings("exchanges/ghost and mychanges/ghost\n"), [])


class Cli(unittest.TestCase):
    def _main(self, root: str) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = g.main(["x", root])
        return rc, buf.getvalue()

    def test_no_spec_files_is_not_applicable(self):
        with _tree({"README.md": "changes/ghost\n"}) as root:
            rc, out = self._main(root)
        self.assertEqual(rc, 4)
        self.assertIn("no change reference was read", out)

    def test_clean_prints_census(self):
        with _tree({"openspec/specs/cap/spec.md": "changes/add-thing\n"}, ACTIVE) as root:
            rc, out = self._main(root)
        self.assertEqual(rc, 0)
        self.assertIn("checked 1 reference(s) in 1 file(s)", out)

    def test_findings_exit_1_and_count(self):
        with _tree({"openspec/specs/cap/spec.md": "changes/a-ghost\nchanges/b-ghost\n"}) as root:
            rc, out = self._main(root)
        self.assertEqual(rc, 1)
        self.assertIn("FAIL: 2 finding(s)", out)
        self.assertIn("changes/a-ghost", out)


if __name__ == "__main__":
    unittest.main()
