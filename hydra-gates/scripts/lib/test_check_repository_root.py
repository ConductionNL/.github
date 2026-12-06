#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 136 (check_repository_root.py).

Run: python3 scripts/lib/test_check_repository_root.py
"""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_repository_root as rr  # noqa: E402

FULL_IGNORE = "\n".join(("/vendor/", "node_modules/", "/coverage/", "playwright-report/", "test-results/",
                         ".e2e-state/", ".phpunit.cache", "*.result.cache", ".stale/")) + "\n"


class ForbiddenTest(unittest.TestCase):
    def test_forbidden_names(self):
        for path in ("composer.phar", "tools/phpstan.phar", "composer-setup.php", "no-admin-idor-findings.log",
                     ".phpunit.result.cache", "check_db.php", "scripts/debug_database_direct.php",
                     "find_objects_simple.py", "cleanup_schema.sh"):
            with self.subTest(path=path):
                self.assertIsNotNone(rr.forbidden_reason(path))

    def test_allowed_names(self):
        for path in ("lib/Service/CheckService.php", "check_list.md", "docs/debug.md", "src/findUser.js",
                     "logs/README.md", "lib/Db/LogMapper.php"):
            with self.subTest(path=path):
                self.assertIsNone(rr.forbidden_reason(path))


class GitignoreTest(unittest.TestCase):
    def test_spellings_that_cover(self):
        for line, entry in (("/vendor/", "vendor/"), ("vendor", "vendor/"), ("**/node_modules/", "node_modules/"),
                            ("*.result.cache", ".phpunit.result.cache"), ("/coverage/*", "coverage/"),
                            (".stale/  # scratch", ".stale/")):
            with self.subTest(line=line):
                self.assertTrue(rr.gitignore_covers([line], entry))

    def test_spellings_that_do_not_cover(self):
        for line, entry in (("tests/coverage/", "coverage/"), ("!vendor/", "vendor/"), ("# .stale/", ".stale/"),
                            ("/tests/e2e/test-results/", "test-results/")):
            with self.subTest(line=line):
                self.assertFalse(rr.gitignore_covers([line], entry))


class MainTest(unittest.TestCase):
    def tree(self, tmp: str, files: dict) -> None:
        for rel, body in files.items():
            p = Path(tmp, rel)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")

    def run_main(self, files: dict, extra: list | None = None) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            self.tree(tmp, files)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = rr.main([tmp, *(extra or [])])
            return rc, out.getvalue()

    def test_clean_root_passes(self):
        rc, out = self.run_main({".gitignore": FULL_IGNORE, "appinfo/info.xml": "", "lib/A.php": ""})
        self.assertEqual(rc, 0, out)
        self.assertIn("0 blocking finding(s)", out)
        self.assertIn("0 undeclared root entr(y/ies)", out)

    def test_missing_gitignore_lists_every_line(self):
        rc, out = self.run_main({"appinfo/info.xml": ""})
        self.assertEqual(rc, 1)
        self.assertIn("9 missing .gitignore line(s)", out)
        self.assertIn(".gitignore [gitignore] does not cover .stale/", out)

    def test_forbidden_file_is_blocking_and_not_also_undeclared(self):
        rc, out = self.run_main({".gitignore": FULL_IGNORE, "composer-setup.php": ""})
        self.assertEqual(rc, 1)
        self.assertIn("composer-setup.php [forbidden]", out)
        self.assertIn("1 blocking finding(s) (1 forbidden file(s)", out)
        self.assertIn("0 undeclared root entr(y/ies)", out)

    def test_undeclared_then_declared(self):
        files = {".gitignore": FULL_IGNORE, "docker/Dockerfile": "", "CHANGELOG.md": ""}
        rc, out = self.run_main(files)
        self.assertEqual(rc, 1)
        self.assertIn("0 blocking finding(s)", out)
        self.assertIn("2 undeclared root entr(y/ies)", out)
        files["openspec/architecture/adr-001-root.md"] = (
            "# Root\n\n```repository-root\ndocker/  # test image\n# a comment line\nCHANGELOG.md\n```\n")
        rc, out = self.run_main(files)
        self.assertEqual(rc, 0, out)
        self.assertIn("(2 declared in openspec/architecture)", out)

    def test_vendor_is_never_judged(self):
        rc, out = self.run_main({".gitignore": FULL_IGNORE, "vendor/x/debug.log": "", "lib/A.php": ""})
        self.assertEqual(rc, 0, out)

    def test_files_from_is_the_tracked_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.tree(tmp, {".gitignore": FULL_IGNORE, "lib/A.php": "", "stray.log": ""})
            listing = Path(tmp, "..", Path(tmp).name + ".files")
            listing.write_text("./.gitignore\n./lib/A.php\n", encoding="utf-8")
            try:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = rr.main([tmp, "--files-from", str(listing)])
            finally:
                listing.unlink()
            self.assertEqual(rc, 0, out.getvalue())

    def test_git_work_tree_reads_tracked_files_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.tree(tmp, {".gitignore": FULL_IGNORE + "*.log\n", "lib/A.php": "", "run.log": ""})
            subprocess.run(["git", "init", "-q", tmp], check=True)
            subprocess.run(["git", "-C", tmp, "add", "-A"], check=True)
            self.assertNotIn("run.log", rr.tracked_files(tmp))
            self.assertIn("lib/A.php", rr.tracked_files(tmp))

    def test_nothing_tracked_is_not_applicable(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = rr.main([tmp])
            self.assertEqual(rc, 4)


if __name__ == "__main__":
    unittest.main()
