"""release.py works out the next version from the branch and its tags.

The cases mirror what the release workflow accepts: stableX.Y only moves
the patch, main carries the next minor, and -beta.N / -rc.N count up from
the last tag. rc and final releases come from stableX.Y only.

Usage:
  python3 scripts/test-release.py
  python3 scripts/test-release.py --positive-control

`--positive-control` makes next_version ignore the tags and requires the
suite to go red. A suite that cannot fail is not evidence.
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("release", HERE / "release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)

BREAK = "--positive-control" in sys.argv
if BREAK:
    sys.argv.remove("--positive-control")
    real = release.next_version
    release.next_version = lambda branch, info, tags, kind: real(branch, info, [], kind)

TAGS = ["v2.1.46", "v2.1.47-beta.1", "v2.1.47-beta.2", "v2.2.0-dev.20261209080812"]


class NextVersion(unittest.TestCase):
    def test_beta_on_stable_counts_up_from_the_last_tag(self):
        self.assertEqual(release.next_version("stable2.1", "2.1.47-beta.2", TAGS, "beta"), "2.1.47-beta.3")

    def test_first_rc_on_stable(self):
        self.assertEqual(release.next_version("stable2.1", "2.1.47-beta.2", TAGS, "rc"), "2.1.47-rc.1")

    def test_final_on_stable_is_the_core(self):
        self.assertEqual(release.next_version("stable2.1", "2.1.47-rc.1", TAGS, "stable"), "2.1.47")

    def test_after_a_final_the_stable_line_moves_one_patch(self):
        tags = TAGS + ["v2.1.47"]
        self.assertEqual(release.next_version("stable2.1", "2.1.47", tags, "beta"), "2.1.48-beta.1")
        self.assertEqual(release.next_version("stable2.1", "2.1.47", tags, "stable"), "2.1.48")

    def test_beta_on_main_takes_mains_line(self):
        self.assertEqual(release.next_version("main", "2.2.0-dev.0", TAGS, "beta"), "2.2.0-beta.1")

    def test_rc_and_final_are_refused_on_main(self):
        for kind in ("rc", "stable"):
            with self.assertRaises(ValueError):
                release.next_version("main", "2.2.0-dev.0", TAGS, kind)

    def test_a_stable_branch_on_another_line_is_refused(self):
        with self.assertRaises(ValueError):
            release.next_version("stable2.1", "2.2.0-beta.1", TAGS, "beta")

    def test_other_branches_are_refused(self):
        with self.assertRaises(ValueError):
            release.next_version("development", "2.1.47", TAGS, "beta")


class Setters(unittest.TestCase):
    def test_info_xml_changes_only_the_version(self):
        xml = "<info>\n    <id>x</id>\n    <version>1.0.0-beta.1</version>\n</info>\n"
        self.assertEqual(release.set_info_version(xml, "1.0.0-beta.2"),
                         "<info>\n    <id>x</id>\n    <version>1.0.0-beta.2</version>\n</info>\n")

    def test_openapi_changes_only_info_version(self):
        doc = '{\n    "openapi": "3.0.0",\n    "info": {\n        "title": "x",\n        "version": "1.0.0"\n    }\n}\n'
        new = release.set_openapi_version(doc, "1.0.1")
        self.assertEqual(json.loads(new)["info"]["version"], "1.0.1")
        self.assertEqual(new, doc.replace('"version": "1.0.0"', '"version": "1.0.1"'))


if __name__ == "__main__":
    result = unittest.main(exit=False).result
    failed = not result.wasSuccessful()
    if BREAK:
        print("positive control:", "red as required" if failed else "STILL GREEN, the suite cannot fail")
        sys.exit(0 if failed else 1)
    sys.exit(1 if failed else 0)
