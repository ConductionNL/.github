#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 137 (check_lib_vocabulary.py).

Run: python3 scripts/lib/test_check_lib_vocabulary.py
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_lib_vocabulary as lv  # noqa: E402


class LibVocabularyTest(unittest.TestCase):
    def run_main(self, paths: list[str]) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            for rel in paths:
                p = Path(tmp, rel)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("<?php\n", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = lv.main([tmp])
            return rc, out.getvalue()

    def test_closed_list_passes(self):
        rc, out = self.run_main(["lib/AppInfo/Application.php", "lib/Kernel/Contracts/Billing/Port.php",
                                 "lib/Contract/Api.php", "lib/Sections/One.php", "lib/Mcp/Tool.php",
                                 "lib/Resources/x.json"])
        self.assertEqual(rc, 0, out)
        self.assertIn("checked 6 top-level lib/ director(y/ies) (6 in the list, 0 area director(y/ies)), 0 finding(s)",
                      out)

    def test_retired_names_point_at_their_successor(self):
        rc, out = self.run_main(["lib/EventListener/A.php", "lib/Cron/B.php", "lib/Job/C.php", "lib/Job/D.php"])
        self.assertEqual(rc, 1)
        self.assertIn("lib/EventListener/ [retired] is retired; its classes move to lib/Listener/", out)
        self.assertIn("lib/Cron/ [retired] is retired; its classes move to lib/BackgroundJob/", out)
        self.assertIn("lib/Job/ [retired]", out)

    def test_single_class_directory(self):
        rc, out = self.run_main(["lib/Analytics/Tracker.php"])
        self.assertEqual(rc, 1)
        self.assertIn("lib/Analytics/ [single-class]", out)

    def test_unknown_directory(self):
        rc, out = self.run_main(["lib/Util/A.php", "lib/Util/B.php"])
        self.assertEqual(rc, 1)
        self.assertIn("lib/Util/ [unknown]", out)

    def test_area_of_role_directories_passes(self):
        rc, out = self.run_main(["lib/Billing/Service/A.php", "lib/Billing/Db/B.php", "lib/Billing/Controller/C.php",
                                 "lib/Billing/BillingRegistrar.php"])
        self.assertEqual(rc, 0, out)
        self.assertIn("1 area director(y/ies)", out)

    def test_area_with_a_single_class_role_directory_passes(self):
        rc, out = self.run_main(["lib/Billing/Service/A.php"])
        self.assertEqual(rc, 0, out)

    def test_area_with_stray_files_or_directories(self):
        rc, out = self.run_main(["lib/Billing/Service/A.php", "lib/Billing/Helper.php", "lib/Billing/Store/S.php"])
        self.assertEqual(rc, 1)
        self.assertIn("lib/Billing/ [not-an-area] holds role directories (Service) and also Store/, Helper.php", out)

    def test_retired_role_inside_an_area_is_not_a_role(self):
        rc, out = self.run_main(["lib/Billing/Service/A.php", "lib/Billing/EventListener/L.php"])
        self.assertEqual(rc, 1)
        self.assertIn("[not-an-area]", out)

    def test_files_at_top_of_lib_are_not_judged(self):
        rc, out = self.run_main(["lib/Service/A.php", "lib/actions.seed.json"])
        self.assertEqual(rc, 0, out)

    def test_no_lib_is_not_applicable(self):
        rc, out = self.run_main(["src/main.js"])
        self.assertEqual(rc, 4)
        self.assertIn("checked 0 top-level lib/ director(y/ies)", out)


if __name__ == "__main__":
    unittest.main()
