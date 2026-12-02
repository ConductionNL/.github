#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Tests for gate-132's checker (check_unbounded_object_search.py), rule by rule.

  1. NO LIMIT IS A FINDING, for findAll, searchObjects and searchObjectsAsArrays.
  2. A LIMIT BOUNDS THE CALL: a `limit`/`_limit` key, a `limit:` argument, a
     `$limit` variable, a positive integer first argument to findAll, or a
     `_limit` set on the query variable earlier in the same method.
  3. AN EXPLICIT UNLIMITED VALUE IS STILL A FINDING without a reason.
  4. `// unbounded: <reason>` on the call or directly above it clears it; a bare
     marker does not, and a marker above an unrelated statement does not.
  5. COMMENTS AND DECLARATIONS ARE NOT CALLS.
  6. THE DIFF SCOPE: only calls on lines the change added or edited; a change
     that touches no call is exit 3; an unresolvable base is exit 2; no PHP
     under lib/ is exit 4.

Run: python3 scripts/lib/test_check_unbounded_object_search.py
"""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_unbounded_object_search as cuo  # noqa: E402


def php(body: str) -> str:
    return '<?php\nclass Fixture {\n    public function run(): array {\n' + body + '\n    }\n}\n'


def verdicts(src: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / 'X.php'
        p.write_text(src, encoding='utf-8')
        return [cuo.finding(c) is not None for c in cuo.scan_file(p, 'lib/X.php')]


class Rules(unittest.TestCase):
    def test_no_limit_is_a_finding_for_each_method(self):
        for call in ("$this->objectService->findAll(['filters' => ['a' => 1]]);",
                     "$this->objectService->searchObjects(['@self' => ['schema' => 3]]);",
                     "$this->objectService->searchObjectsAsArrays($this->q());",
                     "$this->mapper->findAll();"):
            with self.subTest(call=call):
                self.assertEqual(verdicts(php(call)), [True])

    def test_a_limit_bounds_the_call(self):
        for call in ("$this->objectService->findAll(['limit' => 50, 'filters' => []]);",
                     "$this->objectService->searchObjects(['_limit' => 20]);",
                     "$this->mapper->findAll(limit: 10, offset: 0);",
                     "$this->mapper->findAll($limit, $offset);",
                     "$this->mapper->findAll(100, 0);",
                     "$q = ['_limit' => 25];\n$this->objectService->searchObjects($q);",
                     "$q = [\n  'filters' => [],\n  '_limit' => 25,\n];\nreturn $this->objectService->searchObjects($q);",
                     "$q = [];\n$q['_limit'] = 25;\n$this->objectService->searchObjects($q);"):
            with self.subTest(call=call):
                self.assertEqual(verdicts(php(call)), [False])

    def test_a_limit_on_another_variable_does_not_bound_the_call(self):
        src = php("$other = ['_limit' => 5];\n$q = ['filters' => []];\n$this->objectService->searchObjects($q);")
        self.assertEqual(verdicts(src), [True])

    def test_an_explicit_unlimited_value_needs_a_reason(self):
        for call in ("$this->objectService->searchObjects(['_limit' => false]);",
                     "$this->objectService->searchObjects(['_limit' => 'all']);",
                     "$this->objectService->findAll(['limit' => null]);",
                     "$this->mapper->findAll(null, null);",
                     "$this->mapper->findAll(limit: null);",
                     "$this->mapper->findAll(ListQuery::UNBOUNDED);",
                     "$q['_limit'] = 0;\n$this->objectService->searchObjects($q);"):
            with self.subTest(call=call):
                self.assertEqual(verdicts(php(call)), [True])

    def test_a_reason_clears_the_call(self):
        for call in ("// unbounded: the export must hold every row\n$this->objectService->searchObjects(['_limit' => false]);",
                     "$this->mapper->findAll(); // unbounded: three config rows at most",
                     "/* unbounded: a register has a handful of schemas */\n$this->mapper->findAll();",
                     "$rows = $this->objectService->findAll(\n    ['filters' => []] // unbounded: walked once in a repair step\n);"):
            with self.subTest(call=call):
                self.assertEqual(verdicts(php(call)), [False])

    def test_a_bare_marker_or_a_distant_one_does_not(self):
        for call in ("// unbounded:\n$this->mapper->findAll();",
                     "// unbounded: the next call is fine\n$x = 1;\n$this->mapper->findAll();"):
            with self.subTest(call=call):
                self.assertEqual(verdicts(php(call)), [True])

    def test_comments_and_declarations_are_not_calls(self):
        src = php("// $this->mapper->findAll();\n/* ->searchObjects( */\nreturn [];") \
            + "interface I { public function findAll(?int $limit = null): array; }\n"
        self.assertEqual(verdicts(src), [])


def git(cwd: Path, *args: str) -> None:
    subprocess.run(['git', *args], cwd=cwd, check=True, capture_output=True)


class Scope(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        (self.tmp / 'lib').mkdir()
        git(self.tmp, 'init', '-q')
        git(self.tmp, 'config', 'user.email', 'f@example.invalid')
        git(self.tmp, 'config', 'user.name', 'f')
        (self.tmp / 'lib' / 'Old.php').write_text(php('return $this->mapper->findAll();'))
        (self.tmp / 'README.md').write_text('x\n')
        git(self.tmp, 'add', '-A')
        git(self.tmp, 'commit', '-qm', 'base')
        git(self.tmp, 'branch', 'base')

    def run_main(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cuo.main([str(self.tmp), *argv])
        return rc, out.getvalue()

    def test_an_inherited_call_is_out_of_scope(self):
        (self.tmp / 'README.md').write_text('y\n')
        git(self.tmp, 'commit', '-qam', 'docs')
        rc, out = self.run_main('--base', 'base')
        self.assertEqual(rc, cuo.EXIT_EMPTY_SCOPE, out)
        rc, out = self.run_main('--all')
        self.assertEqual(rc, cuo.EXIT_FINDINGS, out)

    def test_a_new_call_is_judged_and_named(self):
        (self.tmp / 'lib' / 'New.php').write_text(php("return $this->objectService->searchObjects(['filters' => []]);"))
        git(self.tmp, 'add', '-A')
        git(self.tmp, 'commit', '-qm', 'new')
        rc, out = self.run_main('--base', 'base')
        self.assertEqual(rc, cuo.EXIT_FINDINGS, out)
        self.assertIn('lib/New.php:4 ->searchObjects() passes no limit', out)
        self.assertNotIn('lib/Old.php', out)
        self.assertIn('checked 1 call(s) in 1 file(s)', out)

    def test_an_untouched_call_in_an_edited_file_stays_out_of_scope(self):
        (self.tmp / 'lib' / 'Old.php').write_text(php(
            "$rows = $this->mapper->findAll(limit: 5);\n"
            'return $this->mapper->findAll();'))
        git(self.tmp, 'commit', '-qam', 'edit')
        rc, out = self.run_main('--base', 'base')
        self.assertEqual(rc, 0, out)
        self.assertIn('checked 1 call(s)', out)

    def test_a_bounded_new_call_passes(self):
        (self.tmp / 'lib' / 'New.php').write_text(php("return $this->objectService->searchObjects(['_limit' => 20]);"))
        git(self.tmp, 'add', '-A')
        git(self.tmp, 'commit', '-qm', 'new')
        rc, out = self.run_main('--base', 'base')
        self.assertEqual(rc, 0, out)

    def test_an_unresolvable_base_is_not_a_pass(self):
        rc, _ = self.run_main('--base', 'no-such-ref')
        self.assertEqual(rc, cuo.EXIT_NO_BASE)

    def test_no_php_under_lib_is_not_applicable(self):
        shutil.rmtree(self.tmp / 'lib')
        rc, _ = self.run_main('--all')
        self.assertEqual(rc, cuo.EXIT_NOT_APPLICABLE)


if __name__ == '__main__':
    unittest.main()
