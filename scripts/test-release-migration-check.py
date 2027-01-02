"""The release workflow refuses a package that lacks a migration class.

Runs the step "Every migration in the source is in the package" of
.github/workflows/release.yml against throwaway source and package trees:
a complete package passes, a package missing a migration file fails, and a
package whose file does not declare its class fails.

Usage:
  python3 scripts/test-release-migration-check.py
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "release.yml"
STEP = "Every migration in the source is in the package"
APP = "demoapp"


def step_script():
    doc = yaml.safe_load(WORKFLOW.read_text())
    for job in doc["jobs"].values():
        for step in job.get("steps", []):
            if step.get("name") == STEP:
                return step["run"]
    raise AssertionError("step %r not found in release.yml" % STEP)


def php(name, declare=True):
    body = "class %s {\n}\n" % name if declare else "// empty\n"
    return "<?php\ndeclare(strict_types=1);\nnamespace OCA\\Demo\\Migration;\n" + body


class MigrationCheck(unittest.TestCase):
    def run_step(self, source, package):
        with tempfile.TemporaryDirectory() as root:
            for rel, text in source.items():
                f = Path(root, rel)
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text)
            for rel, text in package.items():
                f = Path(root, "package", APP, rel)
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text)
            return subprocess.run(
                ["bash", "-e", "-c", step_script()],
                cwd=root,
                env={**os.environ, "APP_NAME": APP},
                capture_output=True,
                text=True,
            )

    def migrations(self):
        return {
            "lib/Migration/Version001000Date20240101000000.php": php("Version001000Date20240101000000"),
            "lib/Migration/Version001001Date20240201000000.php": php("Version001001Date20240201000000"),
        }

    def test_complete_package_passes(self):
        m = self.migrations()
        r = self.run_step(m, m)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("2 migration file(s)", r.stdout)

    def test_missing_migration_fails(self):
        m = self.migrations()
        pkg = dict(m)
        del pkg["lib/Migration/Version001001Date20240201000000.php"]
        r = self.run_step(m, pkg)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Version001001Date20240201000000.php is missing", r.stdout)

    def test_file_without_its_class_fails(self):
        m = self.migrations()
        pkg = dict(m)
        pkg["lib/Migration/Version001000Date20240101000000.php"] = php("Version001000Date20240101000000", declare=False)
        r = self.run_step(m, pkg)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("does not declare class Version001000Date20240101000000", r.stdout)

    def test_app_without_migrations_passes(self):
        r = self.run_step({"appinfo/info.xml": "<info/>"}, {"appinfo/info.xml": "<info/>"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
