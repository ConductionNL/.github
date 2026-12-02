#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_req_format (gate 151). Run with:

    python3 scripts/lib/test_check_req_format.py

Every rule has a planted case that must be reported and a near miss that must
not be, so a rule widened to match everything, or narrowed to match nothing,
turns a test red.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_req_format as crf  # noqa: E402

CLEAN = """# Notes

## Purpose
Notes on a case.

## Requirements

### Requirement: The system MUST store a note (NOTE-1)

The system MUST store a note on a case.

#### Scenario: A note is saved
- GIVEN a case
- WHEN a user adds a note
- THEN the note is stored

### Requirement: Notes carry an author (REQ-NOTES-014)

The system MUST record who wrote a note.

#### Scenario: The author is shown
- GIVEN a note
- WHEN it is listed
- THEN its author is shown

### Requirement: Notes can be filtered (admin only)

The system SHOULD filter notes.

#### Scenario: Filter by author
- GIVEN notes
- WHEN filtered
- THEN only matches show
"""


def rules(text: str) -> list[str]:
    findings, _ = crf.scan_text("spec.md", text)
    return [f.split(" rule=", 1)[1].split(" ", 1)[0] for f in findings]


class Clean(unittest.TestCase):
    def test_the_canonical_form_is_clean(self):
        self.assertEqual(rules(CLEAN), [])

    def test_requirements_are_counted(self):
        _, n = crf.scan_text("spec.md", CLEAN)
        self.assertEqual(n, 3)

    def test_a_long_prefix_id_passes_by_its_final_segment(self):
        # REQ-NOTES-014 is ADR-038's own example: the scanner SEARCHES with
        # [A-Z]{2,5}-[0-9]+[a-z]*, so NOTES-014 at the end is what matches.
        self.assertNotIn("bad-id", rules(CLEAN))

    def test_a_prose_parenthetical_is_not_an_id(self):
        self.assertEqual(rules(CLEAN.replace("(admin only)", "(v2)")), [])


class Rules(unittest.TestCase):
    def test_legacy_heading(self):
        text = CLEAN.replace("### Requirement: The system MUST store a note (NOTE-1)",
                             "### REQ-NT-001: The system MUST store a note")
        self.assertEqual(rules(text), ["legacy-heading"])

    def test_missing_colon(self):
        text = CLEAN.replace("### Requirement: Notes carry", "### Requirement 2: Notes carry")
        self.assertEqual(rules(text), ["missing-colon"])

    def test_id_in_title(self):
        text = CLEAN.replace("### Requirement: Notes carry an author (REQ-NOTES-014)",
                             "### Requirement: REQ-NT-002 Notes carry an author")
        self.assertEqual(rules(text), ["id-in-title"])

    def test_bad_id(self):
        text = CLEAN.replace("(NOTE-1)", "(REQ-R3-004)")
        self.assertEqual(rules(text), ["bad-id"])

    def test_a_lowercase_suffix_letter_is_allowed(self):
        self.assertEqual(rules(CLEAN.replace("(NOTE-1)", "(NOTE-1b)")), [])

    def test_no_scenario(self):
        text = CLEAN.replace("""#### Scenario: A note is saved
- GIVEN a case
- WHEN a user adds a note
- THEN the note is stored
""", "")
        self.assertEqual(rules(text), ["no-scenario"])

    def test_no_scenario_on_the_last_requirement(self):
        text = CLEAN + "\n### Requirement: Trailing requirement\n\nThe system MUST end.\n"
        self.assertEqual(rules(text), ["no-scenario"])

    def test_scenario_heading_form(self):
        text = CLEAN.replace("#### Scenario: Filter by author", "#### Scenario Filter by author")
        self.assertEqual(rules(text), ["scenario-heading-form"])

    def test_a_numbered_scenario_is_allowed(self):
        for numbered in ("#### Scenario 3: Filter by author", "#### Scenario 1b: Filter by author",
                         "#### Scenario LAYER-04b: Filter by author"):
            self.assertEqual(rules(CLEAN.replace("#### Scenario: Filter by author", numbered)), [], numbered)

    def test_a_numbered_scenario_without_colon_is_still_a_finding(self):
        text = CLEAN.replace("#### Scenario: Filter by author", "#### Scenario 3 Filter by author")
        self.assertEqual(rules(text), ["scenario-heading-form"])

    def test_bullet_requirements(self):
        text = CLEAN.replace("## Requirements\n", "## Requirements\n\n- The system MUST do a thing\n- And another\n")
        self.assertEqual(rules(text), ["bullet-requirements"])

    def test_bullets_inside_a_requirement_are_scenario_steps_not_requirements(self):
        self.assertNotIn("bullet-requirements", rules(CLEAN))

    def test_bullets_under_non_functional_requirements_are_not_judged(self):
        text = CLEAN + "\n## Non-Functional Requirements\n\n- **Performance:** fast.\n"
        self.assertEqual(rules(text), [])

    def test_a_fenced_example_of_the_legacy_form_is_not_read(self):
        text = CLEAN + "\n## Migration\n\n```markdown\n### REQ-XX-001: Old form\n```\n"
        self.assertEqual(rules(text), [])

    def test_findings_name_path_and_line(self):
        text = CLEAN.replace("(NOTE-1)", "(REQ-R3-004)")
        findings, _ = crf.scan_text("openspec/specs/notes/spec.md", text)
        self.assertEqual(len(findings), 1)
        self.assertTrue(findings[0].startswith("openspec/specs/notes/spec.md:8 rule=bad-id id=REQ-R3-004"))


class Main(unittest.TestCase):
    def _main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = crf.main(argv)
        return rc, out.getvalue(), err.getvalue()

    def test_usage_error_without_files(self):
        rc, out, _ = self._main(["check_req_format.py"])
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")

    def test_census_line_and_status_zero_with_findings(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "spec.md"
            p.write_text(CLEAN.replace("(NOTE-1)", "(REQ-R3-004)"), encoding="utf-8")
            rc, out, _ = self._main(["check_req_format.py", str(p)])
        self.assertEqual(rc, 0)
        lines = out.strip().splitlines()
        self.assertEqual(lines[-1], "checked 1 spec file(s), 3 requirement(s): 1 finding(s)")
        self.assertEqual(len(lines), 2)

    def test_an_unreadable_file_is_a_finding_not_a_crash(self):
        rc, out, _ = self._main(["check_req_format.py", "/nonexistent/spec.md"])
        self.assertEqual(rc, 0)
        self.assertIn("rule=unreadable", out)
        self.assertIn("checked 0 spec file(s), 0 requirement(s): 1 finding(s)", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
