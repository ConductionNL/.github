#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 134 (check_response_envelope.py).

Run: python3 scripts/lib/test_check_response_envelope.py
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_response_envelope as rec  # noqa: E402


def kinds(body: str) -> list[str]:
    src = "<?php\nclass C extends Controller {\n public function m() {\n" + body + "\n }\n}\n"
    return [k for _, k, _ in rec.judge(src)[0]]


class JudgeTest(unittest.TestCase):
    def test_flat_success_passes(self):
        self.assertEqual(kinds("return new JSONResponse(['id' => 1, 'title' => 'x']);"), [])

    def test_error_with_message_and_slug_passes(self):
        self.assertEqual(kinds(
            "return new JSONResponse(['message' => $this->l10n->t('Not found'), 'error' => 'not-found'],"
            " Http::STATUS_NOT_FOUND);"), [])

    def test_wrapper_is_found(self):
        self.assertEqual(kinds("return new JSONResponse(['message' => 'ok', 'data' => $rows]);"), ["wrapper"])

    def test_message_on_success_is_found(self):
        self.assertEqual(kinds("return new JSONResponse(['message' => 'Deleted'], Http::STATUS_OK);"),
                         ["success-message"])

    def test_error_without_message_is_found(self):
        self.assertEqual(kinds("return new JSONResponse(['error' => 'invalid_limit'], 400);"),
                         ["error-no-message"])

    def test_nested_data_error_is_found(self):
        got = kinds("return new DataResponse(['data' => ['error' => 'x']], Http::STATUS_BAD_REQUEST);")
        self.assertIn("nested-error", got)
        self.assertIn("error-no-message", got)

    def test_named_arguments_are_read(self):
        self.assertEqual(kinds("return new JSONResponse(status: Http::STATUS_CONFLICT, data: ['error' => 'x']);"),
                         ["error-no-message"])

    def test_unknown_status_judges_only_the_wrapper(self):
        self.assertEqual(kinds("return new JSONResponse(['error' => 'x'], $code);"), [])
        self.assertEqual(kinds("return new JSONResponse(['message' => 'x', 'data' => 1], $code);"), ["wrapper"])

    def test_variable_payload_is_counted_not_judged(self):
        findings, census = rec.judge("<?php new JSONResponse($result, 400);")
        self.assertEqual(findings, [])
        self.assertEqual(census["unjudged"], 1)

    def test_commented_out_response_is_ignored(self):
        self.assertEqual(kinds("// return new JSONResponse(['error' => 'x'], 400);"), [])

    def test_nested_message_key_is_not_top_level(self):
        self.assertEqual(kinds("return new JSONResponse(['items' => ['message' => 'x']]);"), [])

    def test_line_number_names_the_call(self):
        findings, _ = rec.judge("<?php\n\n\nreturn new JSONResponse(['error' => 'x'], 404);")
        self.assertEqual(findings[0][0], 4)


class MainTest(unittest.TestCase):
    def run_main(self, files: dict) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            for rel, body in files.items():
                p = Path(tmp, rel)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(body, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = rec.main([tmp])
            return rc, out.getvalue()

    def test_no_controller_is_not_applicable(self):
        rc, out = self.run_main({"lib/Service/S.php": "<?php class S {}"})
        self.assertEqual(rc, 4)
        self.assertIn("checked 0 controller file(s)", out)

    def test_ocs_controller_is_skipped(self):
        rc, _ = self.run_main({"lib/Controller/O.php":
                               "<?php class O extends OCSController { function f() {"
                               " return new DataResponse(['error' => 'x'], 400); } }"})
        self.assertEqual(rc, 4)

    def test_area_controller_is_judged_and_named(self):
        rc, out = self.run_main({"lib/Search/Controller/S.php":
                                 "<?php class S extends Controller { function f() {"
                                 " return new JSONResponse(['error' => 'x'], 404); } }"})
        self.assertEqual(rc, 1)
        self.assertIn("lib/Search/Controller/S.php:1 [error-no-message]", out)
        self.assertIn("checked 1 controller file(s), 1 response literal(s), 1 finding(s)", out)

    def test_clean_controller_passes_with_census(self):
        rc, out = self.run_main({"lib/Controller/A.php":
                                 "<?php class A extends Controller { function f() {"
                                 " return new JSONResponse(['id' => 1]); } }"})
        self.assertEqual(rc, 0)
        self.assertIn("shapes: 1 flat success", out)

    def test_files_from_limits_the_judged_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("A", "B"):
                p = Path(tmp, "lib/Controller", f"{name}.php")
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("<?php new JSONResponse(['error' => 'x'], 404);", encoding="utf-8")
            listing = Path(tmp, "files.txt")
            listing.write_text("lib/Controller/A.php\n", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = rec.main([tmp, "--files-from", str(listing)])
            self.assertEqual(rc, 1)
            self.assertNotIn("B.php", out.getvalue())
            self.assertIn("checked 1 controller file(s)", out.getvalue())


if __name__ == "__main__":
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    unittest.main()
