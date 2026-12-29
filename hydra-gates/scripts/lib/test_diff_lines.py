#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for diff_lines.py: the NEW/INHERITED split of a range's findings."""

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diff_lines  # noqa: E402


def git(d, *a):
    return subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()


class Repo:
    """lib/A.php has 5 lines at the base; the head rewrites line 3 and adds
    line 6. lib/T.php is unchanged."""

    def __init__(self):
        self.d = tempfile.mkdtemp()
        git(self.d, "init", "-q")
        os.makedirs(os.path.join(self.d, "lib"))
        self.write("lib/A.php", ["<?php", "a", "b", "c", "d"])
        self.write("lib/T.php", ["<?php", "trait T {}"])
        self.commit()
        self.base = git(self.d, "rev-parse", "HEAD")
        self.write("lib/A.php", ["<?php", "a", "B", "c", "d", "e"])
        self.commit()
        self.head = git(self.d, "rev-parse", "HEAD")

    def write(self, path, lines):
        open(os.path.join(self.d, path), "w").write("\n".join(lines) + "\n")

    def commit(self):
        git(self.d, "add", "-A")
        git(self.d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c")

    def lines_file(self):
        out = io.StringIO()
        with redirect_stdout(out):
            diff_lines.main(["lines", self.base, self.head, "--repo", self.d])
        p = os.path.join(self.d, ".lines.json")
        open(p, "w").write(out.getvalue())
        return p

    def classify(self, tool, report_text, rc=None):
        rp = os.path.join(self.d, ".report")
        open(rp, "w").write(report_text)
        args = ["classify", tool, rp, "--lines", self.lines_file(), "--repo", self.d]
        if rc is not None:
            args += ["--rc", str(rc)]
        out = io.StringIO()
        with redirect_stdout(out):
            code = diff_lines.main(args)
        return code, out.getvalue()


def phpcs(path, line):
    return json.dumps({"files": {path: {"messages": [{"type": "ERROR", "line": line, "source": "S", "message": "m"}]}}})


class DiffLinesTest(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.a = os.path.join(self.r.d, "lib/A.php")

    def tearDown(self):
        shutil.rmtree(self.r.d, ignore_errors=True)

    def test_lines_are_the_changed_and_added_ones(self):
        data = json.load(open(self.r.lines_file()))
        self.assertEqual(data, {"lib/A.php": [[3, 3], [6, 6]]})

    def test_finding_on_a_changed_line_is_new_and_fails(self):
        code, out = self.r.classify("phpcs", phpcs(self.a, 3), rc=1)
        self.assertEqual(code, 1)
        self.assertIn("NEW        lib/A.php:3", out)

    def test_finding_on_an_untouched_line_of_a_touched_file_is_inherited(self):
        code, out = self.r.classify("phpcs", phpcs(self.a, 2), rc=1)
        self.assertEqual(code, 0)
        self.assertIn("INHERITED  lib/A.php:2", out)

    def test_finding_in_an_unchanged_file_is_inherited(self):
        code, _ = self.r.classify("phpstan", json.dumps({"files": {os.path.join(self.r.d, "lib/T.php"): {"messages": [{"line": 2, "message": "m"}]}}}), rc=1)
        self.assertEqual(code, 0)

    def test_finding_on_a_path_outside_the_repository_counts(self):
        code, out = self.r.classify("phpcs", phpcs("/nowhere/X.php", 1), rc=1)
        self.assertEqual(code, 1)
        self.assertIn("unmapped-path", out)

    def test_a_file_less_error_counts(self):
        code, _ = self.r.classify("phpstan", json.dumps({"files": {}, "errors": ["bootstrap failed"]}), rc=1)
        self.assertEqual(code, 1)

    def test_unreadable_report_is_not_a_pass(self):
        code, _ = self.r.classify("phpcs", "Fatal error: out of memory", rc=3)
        self.assertEqual(code, diff_lines.INFRA)
        code, _ = self.r.classify("phpstan", "Fatal error: out of memory")
        self.assertEqual(code, diff_lines.INFRA)

    def test_a_tool_that_had_nothing_to_examine_passes(self):
        code, _ = self.r.classify("phpstan", "Diff scope: no changed file under lib/, so phpstan has nothing to examine.", rc=0)
        self.assertEqual(code, 0)

    def test_failed_tool_with_no_finding_is_not_a_pass(self):
        code, _ = self.r.classify("phpmd", "", rc=255)
        self.assertEqual(code, diff_lines.INFRA)

    def test_clean_report_passes(self):
        code, _ = self.r.classify("phpcs", json.dumps({"files": {}}), rc=0)
        self.assertEqual(code, 0)
        code, _ = self.r.classify("phpmd", "", rc=0)
        self.assertEqual(code, 0)

    def test_every_report_format(self):
        new_line = {
            "psalm": json.dumps([{"severity": "error", "file_path": self.a, "line_from": 6, "type": "T", "message": "m"},
                                 {"severity": "info", "file_path": self.a, "line_from": 3, "type": "I", "message": "m"}]),
            "phpmd": "%s:3\tUnusedLocalVariable\tAvoid unused local variables\n" % self.a,
            "eslint": json.dumps([{"filePath": self.a, "messages": [{"severity": 2, "line": 3, "ruleId": "r", "message": "m"},
                                                                     {"severity": 1, "line": 2, "ruleId": "w", "message": "m"}]}]),
            "stylelint": json.dumps([{"source": self.a, "warnings": [{"severity": "error", "line": 6, "rule": "r", "text": "t"}]}]),
        }
        for tool, text in new_line.items():
            code, out = self.r.classify(tool, text, rc=1)
            self.assertEqual(code, 1, tool + "\n" + out)
            self.assertIn("1 NEW", out, tool)
        code, out = self.r.classify("phpmd", "%s:2\tRule\tdesc\n" % self.a, rc=2)
        self.assertEqual(code, 0, out)

    def test_phpmd_json_documents_concatenated(self):
        doc = lambda line: json.dumps({"files": [{"file": self.a, "violations": [{"beginLine": line, "rule": "R", "description": "d"}]}]})
        code, out = self.r.classify("phpmd", doc(2) + "\n" + doc(6), rc=2)
        self.assertEqual(code, 1, out)
        self.assertIn("1 NEW finding(s)", out)
        self.assertIn("1 INHERITED", out)


if __name__ == "__main__":
    unittest.main()
