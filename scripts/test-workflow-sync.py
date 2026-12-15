"""workflow-sync.py renders the canonical callers and carries app settings over.

The cases mirror ADR-141: three callers, the required check job ids kept, one
pin in every call, the app's quality settings (comments included) carried over
verbatim, every other workflow deleted unless kept, and an app with jobs the
sync cannot carry over refused rather than flattened.

Usage:
  python3 scripts/test-workflow-sync.py
  python3 scripts/test-workflow-sync.py --positive-control

`--positive-control` makes the renderer drop the app's quality block and
requires the suite to go red. A suite that cannot fail is not evidence.
"""
import importlib.util
import re
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("workflow_sync", HERE / "workflow-sync.py")
ws = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ws)

BREAK = "--positive-control" in sys.argv
if BREAK:
    sys.argv.remove("--positive-control")
    real = ws.render
    ws.render = lambda config, app, pin, note: real({**config, "quality": None}, app, pin, note)

PIN = "0123456789abcdef0123456789abcdef01234567"

CODE_QUALITY = """name: Code Quality
on:
  push:
    branches: [main]
jobs:
  quality:
    permissions:
      contents: write
    uses: ConductionNL/.github/.github/workflows/quality.yml@main
    with:
      app-name: demo
      # Why psalm is on: kept through the sync.
      enable-psalm: true
      frontend-checks: '["check:manifest"]'

  l10n-parity:
    runs-on: ubuntu-latest
    steps:
      - run: npm run check:l10n
"""

RELEASE = """name: Release
on:
  push:
    branches: [main]
jobs:
  unstable:
    uses: ConductionNL/.github/.github/workflows/release.yml@abc
    with:
      release-type: unstable
      branch-model: main
      app-name: demo
      verify-vendor-deps: true
    secrets: inherit
  release:
    uses: ConductionNL/.github/.github/workflows/release.yml@abc
    with:
      release-type: stable
      app-name: demo
"""

DOCS = """name: Documentation
on: push
jobs:
  deploy:
    uses: ConductionNL/.github/.github/workflows/documentation.yml@abc
    with:
      cname: demo.conduction.nl
      worker-name: demo-docs
"""

SIMPLE = """name: X
on: push
jobs:
  %s:
    runs-on: ubuntu-latest
    steps:
      - run: true
"""


def make_app(files):
    d = tempfile.mkdtemp()
    wf = Path(d) / ".github" / "workflows"
    wf.mkdir(parents=True)
    for name, text in files.items():
        (wf / name).write_text(text)
    return d


def default_app():
    return make_app({
        "code-quality.yml": CODE_QUALITY,
        "release.yml": RELEASE,
        "documentation.yml": DOCS,
        "codeql.yml": SIMPLE % "analyze",
        "branch-protection.yml": SIMPLE % "branch-protection",
        "mirror-to-codeberg.yml": SIMPLE % "mirror",
        "issue-triage.yml": SIMPLE % "triage",
        "container-image.yml": SIMPLE % "image",
    })


class Render(unittest.TestCase):
    def setUp(self):
        self.app = default_app()
        self.writes, self.deletes, self.boot = ws.plan(self.app, "demo", PIN, "note")

    def test_three_callers(self):
        self.assertEqual(sorted(self.writes), ["ci.yml", "mirror.yml", "release.yml"])

    def test_required_check_job_ids_are_kept(self):
        jobs = yaml.safe_load(self.writes["ci.yml"])["jobs"]
        self.assertIn("quality", jobs)
        self.assertIn("branch-protection", jobs)
        self.assertTrue(jobs["quality"]["uses"].startswith("ConductionNL/.github/.github/workflows/quality.yml@"))
        self.assertTrue(jobs["branch-protection"]["uses"].startswith("ConductionNL/.github/.github/workflows/branch-protection.yml@"))

    def test_one_pin_everywhere(self):
        pins = set()
        for text in self.writes.values():
            pins |= set(re.findall(r"ConductionNL/\.github/\.github/workflows/[a-z-]+\.yml@(\S+)", text))
        self.assertEqual(pins, {PIN})

    def test_quality_settings_and_comments_carried_over(self):
        ci = self.writes["ci.yml"]
        self.assertIn("# Why psalm is on: kept through the sync.", ci)
        w = yaml.safe_load(ci)["jobs"]["quality"]["with"]
        self.assertEqual(w["enable-psalm"], True)
        self.assertEqual(w["frontend-checks"], '["check:manifest"]')
        self.assertEqual(w["app-name"], "demo")

    def test_orchestrator_facts(self):
        w = yaml.safe_load(self.writes["ci.yml"])["jobs"]["fleet"]["with"]
        self.assertEqual(w["enable-codeql"], True)
        self.assertEqual(w["enable-l10n-parity"], True)
        self.assertEqual(w["docs-cname"], "demo.conduction.nl")
        self.assertEqual(w["docs-worker-name"], "demo-docs")
        self.assertNotIn("enable-scorecard", w)

    def test_release_extras_without_own_keys(self):
        jobs = yaml.safe_load(self.writes["release.yml"])["jobs"]
        self.assertEqual(jobs["unstable"]["with"]["verify-vendor-deps"], True)
        self.assertEqual(jobs["unstable"]["with"]["release-type"], "unstable")
        self.assertEqual(jobs["release"]["with"]["verify-vendor-deps"], True)

    def test_triggers_only_main_and_stable(self):
        on = yaml.safe_load(self.writes["ci.yml"])[True]
        self.assertEqual(on["pull_request"]["branches"], ["main", "stable*"])
        self.assertEqual(on["push"]["branches"], ["main", "stable*"])

    def test_absorbed_files_deleted_unknown_kept(self):
        self.assertIn("code-quality.yml", self.deletes)
        self.assertIn("codeql.yml", self.deletes)
        self.assertIn("issue-triage.yml", self.deletes)
        self.assertNotIn("container-image.yml", self.deletes)
        self.assertIn("container-image.yml", yaml.safe_load(self.boot)["keep"])

    def test_second_run_is_stable(self):
        ws.apply(self.app, "demo", PIN, "note")
        again, deletes, boot = ws.plan(self.app, "demo", PIN, "note")
        self.assertIsNone(boot)
        self.assertEqual(deletes, [])
        for name, text in again.items():
            self.assertEqual((Path(self.app) / ".github/workflows" / name).read_text(), text)


class Refuse(unittest.TestCase):
    def test_unknown_job_in_absorbed_file(self):
        app = make_app({"code-quality.yml": CODE_QUALITY + "\n  frontend-coverage:\n    runs-on: ubuntu-latest\n    steps:\n      - run: true\n"})
        with self.assertRaises(ws.NeedsHandMigration):
            ws.plan(app, "demo", PIN, "note")

    def test_release_with_extra_job_is_kept_not_rendered(self):
        app = make_app({"release.yml": RELEASE + "  provenance:\n    runs-on: ubuntu-latest\n    steps:\n      - run: true\n"})
        writes, deletes, boot = ws.plan(app, "demo", PIN, "note")
        self.assertNotIn("release.yml", writes)
        self.assertNotIn("release.yml", deletes)


class Templates(unittest.TestCase):
    def test_orchestrator_routes_every_leg(self):
        doc = yaml.safe_load((HERE.parent / ".github/workflows/ci.yml").read_text())
        jobs = doc["jobs"]
        outputs = set(jobs["route"]["outputs"])
        for name, job in jobs.items():
            if name == "route":
                continue
            self.assertEqual(job.get("needs"), "route", name)
            self.assertIn(f"needs.route.outputs.{name} == 'true'", job.get("if", ""), name)
            self.assertIn(name, outputs, name)


if __name__ == "__main__":
    unittest.main()
