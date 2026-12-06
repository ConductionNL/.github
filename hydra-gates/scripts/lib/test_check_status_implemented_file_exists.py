#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 149 (check_status_implemented_file_exists.py).

Run: python3 scripts/lib/test_check_status_implemented_file_exists.py
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_status_implemented_file_exists as gate  # noqa: E402

INFO = "<?xml version=\"1.0\"?>\n<info><id>demo</id></info>\n"
SERVICE = (
    "<?php\nnamespace OCA\\Demo\\Service;\n"
    "class InvoiceService {\n    public function send(): void {}\n}\n"
)
ENTITY = (
    "<?php\nnamespace OCA\\Demo\\Db;\n"
    "class Invoice extends Entity {\n    protected ?string $dueDate = null;\n}\n"
)


def tree(files: dict) -> Path:
    root = Path(tempfile.mkdtemp(prefix="gate149-"))
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


def app(spec: str, extra: dict | None = None) -> Path:
    files = {
        "appinfo/info.xml": INFO,
        "lib/Service/InvoiceService.php": SERVICE,
        "lib/Db/Invoice.php": ENTITY,
        "openspec/specs/invoices/spec.md": spec,
    }
    files.update(extra or {})
    return tree(files)


def run(root: Path) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = gate.main(["check_status_implemented_file_exists.py", str(root)])
    return rc, buf.getvalue()


def requirement(status: str, body: str) -> str:
    return f"# Invoices\n\n## Requirements\n\n### Requirement: Send invoices\n\n**Status:** {status}\n\n{body}\n"


class StatusImplementedTest(unittest.TestCase):

    def test_missing_file_under_implemented_is_a_finding(self):
        rc, out = run(app(requirement("Implemented", "Sending lives in `lib/Service/MailService.php`.")))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("lib/Service/MailService.php", out)
        self.assertIn("1 finding(s)", out)

    def test_existing_file_passes(self):
        rc, out = run(app(requirement("Implemented", "Sending lives in `lib/Service/InvoiceService.php`.")))
        self.assertEqual(rc, gate.EXIT_PASS)
        self.assertIn("0 finding(s)", out)

    def test_missing_method_on_own_class_is_a_finding(self):
        rc, out = run(app(requirement("done", "Call `InvoiceService::cancel()` to stop a run.")))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("`InvoiceService` has no `cancel` method", out)

    def test_existing_method_passes(self):
        rc, _ = run(app(requirement("done", "Call `InvoiceService::send()` to deliver.")))
        self.assertEqual(rc, gate.EXIT_PASS)

    def test_entity_magic_accessor_is_not_a_finding(self):
        rc, _ = run(app(requirement("done", "The due date comes from `Invoice::getDueDate()`.")))
        self.assertEqual(rc, gate.EXIT_PASS)

    def test_class_constant_reference_is_not_a_method(self):
        rc, _ = run(app(requirement("done", "Registered as `InvoiceService::class` in `lib/Service/InvoiceService.php`.")))
        self.assertEqual(rc, gate.EXIT_PASS)

    def test_foreign_class_is_unverifiable_not_a_finding(self):
        rc, out = run(app(requirement("done", "Saves through `ObjectService::saveObject()` and `lib/Service/InvoiceService.php`.")))
        self.assertEqual(rc, gate.EXIT_PASS)
        self.assertIn("1 cite a class declared outside", out)

    def test_in_progress_requirement_is_not_judged(self):
        rc, _ = run(app(requirement("in-progress", "Will live in `lib/Service/MailService.php`.")))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_spec_status_is_inherited(self):
        spec = "---\nstatus: done\n---\n# Invoices\n\n### Requirement: Send\n\nIn `lib/Service/MailService.php`.\n"
        rc, out = run(app(spec))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("is marked done", out)

    def test_own_status_overrides_the_spec(self):
        spec = ("---\nstatus: done\n---\n# Invoices\n\n### Requirement: Send\n\n**Status:** planned\n\n"
                "In `lib/Service/MailService.php`.\n")
        rc, _ = run(app(spec))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_negated_sentence_is_not_a_claim(self):
        body = "- **THEN** `src/views/OldBuilder.vue` and its store\n  are removed from the app."
        rc, _ = run(app(requirement("done", body)))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_sentence_naming_another_repo_is_not_a_claim(self):
        rc, _ = run(app(requirement("done", "Search is provided by OpenRegister (`lib/Search/ObjectsProvider.php`).")))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_fenced_code_and_tag_lines_are_not_claims(self):
        body = ("```php\n$x = new Foo(); // lib/Service/Nope.php\n```\n\n"
                "@e2e exclude asserted by `tests/Unit/NopeTest.php`\n")
        rc, _ = run(app(requirement("done", body)))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_wildcard_path_is_not_judged(self):
        rc, _ = run(app(requirement("done", "Fragments in `lib/Settings/register.d/*.json`.")))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_build_output_is_not_judged(self):
        rc, _ = run(app(requirement("done", "Loaded from `js/demo-leaves.js`.")))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)

    def test_own_namespace_class_must_exist(self):
        rc, out = run(app(requirement("done", "Dispatches `OCA\\Demo\\Event\\InvoiceSent`.")))
        self.assertEqual(rc, gate.EXIT_FAIL)
        self.assertIn("OCA\\Demo\\Event\\InvoiceSent", out)

    def test_no_specs_is_not_applicable(self):
        rc, _ = run(tree({"appinfo/info.xml": INFO}))
        self.assertEqual(rc, gate.EXIT_NOT_APPLICABLE)


if __name__ == "__main__":
    unittest.main()
