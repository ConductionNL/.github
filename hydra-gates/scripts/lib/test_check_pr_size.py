#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 126 acceptance: each scenario of the pr-size story, on a real git repo."""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, "check_pr_size.py")


def git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


def write(repo, path, lines):
    full = os.path.join(repo, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as handle:
        handle.write("".join("line %d\n" % n for n in range(lines)))


class PrSizeGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        write(self.repo, "README.md", 1)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")

    def tearDown(self):
        self.tmp.cleanup()

    def branch(self, name, files):
        git(self.repo, "checkout", "-q", "-b", name)
        for path, lines in files.items():
            write(self.repo, path, lines)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change")

    def run_gate(self, created="", head=""):
        env = dict(os.environ, HYDRA_GATE_BASE_REF="main",
                   HYDRA_GATE_PR_CREATED_AT=created, HYDRA_GATE_HEAD_REF=head)
        done = subprocess.run([sys.executable, CHECKER, self.repo], capture_output=True,
                              text=True, env=env)
        return done.returncode, done.stdout

    def test_fails_above_limit_and_names_five_largest_files(self):
        self.branch("feature/1/big", {"lib/A.php": 600, "lib/B.php": 500, "lib/C.php": 3,
                                      "lib/D.php": 2, "lib/E.php": 1, "lib/F.php": 1})
        code, out = self.run_gate(created="2026-12-31T00:00:00Z")
        self.assertEqual(code, 1)
        self.assertIn("1107", out)
        self.assertIn("lib/A.php", out)
        self.assertIn("lib/E.php", out)
        self.assertNotIn("lib/F.php", out)

    def test_excluded_files_are_not_counted(self):
        self.branch("feature/1/locks", {
            "composer.lock": 5000, "app/package-lock.json": 5000, "sigrid.yaml": 900,
            "tools/sig/deptrac/areas.yaml": 900, "l10n/nl.js": 900, "psalm-baseline.xml": 900,
            "js/__snapshots__/x.snap": 900, "dist/app.js": 900, "lib/Real.php": 400})
        code, out = self.run_gate(created="2026-12-31T00:00:00Z")
        self.assertEqual(code, 0, out)
        self.assertIn("checked 400 hand-written line(s) in 1 file(s)", out)

    def test_promotion_snapshot_passes(self):
        self.branch("feature/promote/refactoring-20261231-0900", {"lib/A.php": 2000})
        code, out = self.run_gate(created="2026-12-31T00:00:00Z", head="feature/promote/refactoring-20261231-0900")
        self.assertEqual(code, 0, out)
        self.assertIn("INFO", out)

    def test_pr_opened_before_cutoff_is_grandfathered(self):
        self.branch("feature/1/old", {"lib/A.php": 2000})
        code, out = self.run_gate(created="2026-12-30T19:59:59Z")
        self.assertEqual(code, 0, out)
        self.assertIn("grandfathered", out)

    def test_pr_at_the_limit_passes(self):
        self.branch("feature/1/limit", {"lib/A.php": 1000})
        code, out = self.run_gate(created="2026-12-31T00:00:00Z")
        self.assertEqual(code, 0, out)

    def test_no_base_is_not_applicable(self):
        done = subprocess.run([sys.executable, CHECKER, self.repo], capture_output=True, text=True,
                              env={k: v for k, v in os.environ.items() if k != "HYDRA_GATE_BASE_REF"})
        self.assertEqual(done.returncode, 4)
        self.assertIn("checked 0 hand-written line(s)", done.stdout)


if __name__ == "__main__":
    unittest.main()
