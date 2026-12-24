#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for the scan-fitted counting of gate-122's checker (check_sig_maintainability.py):
ScanUnitReader (PHP unit lines from signature to closing brace, file-level code as
one unit, `??` / `??=` as a decision point) and php_call_fan_in (module fan-in per
incoming call site). Ported from openregister tools/sig/test_scan_unit_reader.py and
tools/sig/test_estimator_fanin.py."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_sig_maintainability as tool  # noqa: E402

PHP = """<?php
namespace A;

use B\\C;

class Thing {
    public const X = 1;

    public function pick(?array $a, ?string $b): string {
        // a comment line inside the body

        $v = $a['k'] ?? null;
        $b ??= 'x';
        return $v ?? $b;
    }
}
"""

FILES = {
    "lib/Ref.php": "<?php\nnamespace A;\nclass Ref {\n const KIND = 1;\n public function __construct(public int $id) {}\n}\n",
    "lib/Base.php": "<?php\nnamespace A;\nabstract class Base {\n protected function log(string $m): void {}\n public function name(): string { return ''; }\n}\n",
    "lib/Child.php": ("<?php\nnamespace A;\nclass Child extends Base {\n"
                      " public function __construct(private Helper $helper) {}\n"
                      " public function run(Ref $unused): void {\n"
                      "  $this->log('x'); $this->log('y'); parent::name();\n"
                      "  $a = new Ref(1); $b = new Ref(2); $k = Ref::KIND;\n"
                      "  $this->helper->help(); $this->helper->magic();\n"
                      "  // new Ref(3) in a comment does not count\n"
                      " }\n}\n"),
    "lib/Helper.php": "<?php\nnamespace A;\nclass Helper {\n public function help(): void {}\n public function __call($n, $a) {}\n}\n",
}


class ScanUnitReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lizard, why = tool.load_lizard()
        if not lizard:
            raise unittest.SkipTest(f"lizard unavailable: {why}")
        cls.lizard = lizard
        cls.plain = tool.UnitReader(lizard).units("lib/Thing.php", "php", PHP)
        cls.scan = tool.ScanUnitReader(lizard).units("lib/Thing.php", "php", PHP)

    def unit(self, rows, name):
        return next(u for u in rows if u["name"].endswith(name))

    def test_size_is_signature_to_closing_brace(self):
        u = self.unit(self.scan, "pick")
        self.assertEqual(u["nloc"], u["end"] - u["start"] + 1)
        self.assertGreater(u["nloc"], self.unit(self.plain, "pick")["nloc"])

    def test_each_null_coalesce_is_a_branch(self):
        self.assertEqual(self.unit(self.scan, "pick")["ccn"], self.unit(self.plain, "pick")["ccn"] + 3)

    def test_code_outside_units_is_one_file_unit(self):
        f = self.unit(self.scan, "<file>")
        expected = len(tool.code_lines(PHP, "php")) - sum(u["nloc"] for u in self.plain)
        self.assertEqual((f["nloc"], f["ccn"], f["params"]), (expected, 1, 0))

    def test_other_languages_are_unchanged(self):
        js = "function f(a, b) {\n  // c\n\n  return a ?? b;\n}\n"
        self.assertEqual(tool.ScanUnitReader(self.lizard).units("src/f.js", "javascript", js),
                         tool.UnitReader(self.lizard).units("src/f.js", "javascript", js))


class CallFanInTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        for rel, text in FILES.items():
            path = os.path.join(self.dir.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(text)

    def tearDown(self):
        self.dir.cleanup()

    def fan(self, mode="props", consts=False):
        return tool.php_call_fan_in(self.dir.name, sorted(FILES), mode, consts)

    def test_new_sites_count_each_not_per_file(self):
        self.assertEqual(self.fan()["lib/Ref.php"], 2)

    def test_constants_count_only_when_asked(self):
        self.assertEqual(self.fan(consts=True)["lib/Ref.php"], 3)

    def test_inherited_and_parent_calls_count_for_the_base(self):
        self.assertEqual(self.fan()["lib/Base.php"], 3)

    def test_typed_property_calls_count_only_declared_methods(self):
        self.assertEqual(self.fan()["lib/Helper.php"], 1)
        self.assertEqual(self.fan("magic")["lib/Helper.php"], 2)

    def test_structure_uses_call_fan_in_when_given(self):
        deps = {f: set() for f in FILES}
        rep = tool.structure(self.dir.name, FILES, deps, fan_in={"lib/Ref.php": 99})
        self.assertEqual(rep["fan_in"], "call sites")
        self.assertTrue(rep["highest_fan_in"][0].startswith("lib/Ref.php (fan-in 99"))


class CountingTest(unittest.TestCase):
    """build_report's `counting`: the committed floors were recorded with the plain
    counting, so floor_check and gate 123 must measure with it (a floor compared under
    the scan counting failed in every app on the counting change alone)."""

    @classmethod
    def setUpClass(cls):
        lizard, why = tool.load_lizard()
        if not lizard:
            raise unittest.SkipTest(f"lizard unavailable: {why}")
        cls.lizard = lizard

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        files = dict(FILES, **{"lib/Thing.php": PHP})
        for rel, text in files.items():
            path = os.path.join(self.dir.name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                fh.write(text)

    def tearDown(self):
        self.dir.cleanup()

    def report(self, counting):
        return tool.build_report(self.dir.name, self.lizard, None, counting=counting)

    def test_plain_counts_modules_not_call_sites(self):
        self.assertEqual(self.report("plain")["structure"]["php"]["fan_in"], "modules")
        self.assertEqual(self.report("scan")["structure"]["php"]["fan_in"], "call sites")

    def test_plain_has_no_file_units(self):
        def has_file_unit(counting):
            return any("<file>" in u for u in self.report(counting)["languages"]["php"]["largest_units"])
        self.assertTrue(has_file_unit("scan"))
        self.assertFalse(has_file_unit("plain"))

    def test_unknown_counting_is_refused(self):
        with self.assertRaises(ValueError):
            self.report("fitted")

    def test_floor_check_measures_with_the_plain_counting(self):
        import floor_check
        self.assertEqual(floor_check.COUNTING, "plain")


if __name__ == "__main__":
    unittest.main()
