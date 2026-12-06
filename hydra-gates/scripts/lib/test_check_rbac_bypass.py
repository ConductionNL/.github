#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_rbac_bypass (gate-142). Run with:

    python3 scripts/lib/test_check_rbac_bypass.py
"""
from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_rbac_bypass as g  # noqa: E402


def _run(files: dict[str, str]) -> tuple[list[str], list[str], str]:
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for rel, text in files.items():
            p = Path(d) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
            paths.append(str(p))
        buf = io.StringIO()
        with redirect_stdout(buf):
            g.main(["x"] + paths)
    lines = buf.getvalue().splitlines()
    findings = [ln for ln in lines if not ln.startswith(("#", "REPORT"))]
    reports = [ln for ln in lines if ln.startswith("REPORT")]
    return findings, reports, lines[-1]


SERVICE = """<?php
namespace OCA\\Fx\\Service;

class ThingService
{
    public function all(): array
    {
%s
    }
}
"""


class RbacBypass(unittest.TestCase):
    def test_every_spelling_is_a_bypass(self):
        for call in (
            "return $this->objects->findAll(['register' => 1], _rbac: false);",
            "return $this->objects->findAll(['register' => 1], _multitenancy: false);",
            "return $this->objects->findAll(['register' => 1, '_rbac' => false]);",
            "return $this->objects->findAll(['register' => 1, \"_multitenancy\" => false]);",
            "return $this->store->one(id: 1, rbac: false);",
            "return $this->store->all(['rbac' => false]);",
        ):
            with self.subTest(call=call):
                found, _, summary = _run({"lib/Service/ThingService.php": SERVICE % call})
                self.assertEqual(len(found), 1, found)
                self.assertIn("1 bypass(es)", summary)

    def test_true_and_comments_are_not_bypasses(self):
        found, _, summary = _run({"lib/Service/ThingService.php": SERVICE % """
        // findAll(_rbac: false) would be wrong here
        return $this->objects->findAll([], _rbac: true, _multitenancy: $flag);"""})
        self.assertEqual(found, [])
        self.assertIn("0 bypass(es)", summary)

    def test_reason_on_the_line_or_above_turns_it_into_a_report(self):
        found, reports, summary = _run({"lib/Service/ThingService.php": SERVICE % """
        // rbac-bypass: the dashboard counts every tenant's open items
        return $this->objects->findAll(
            [],
            _rbac: false,
            _multitenancy: false
        );"""})
        self.assertEqual(found, [])
        self.assertEqual(len(reports), 2)
        self.assertIn("the dashboard counts every tenant's open items", reports[0])
        self.assertIn("2 annotated", summary)

    def test_an_empty_reason_is_no_reason(self):
        found, _, _ = _run({"lib/Service/ThingService.php": SERVICE % """
        return $this->objects->findAll([], _rbac: false); // rbac-bypass:"""})
        self.assertEqual(len(found), 1)

    def test_allowed_places(self):
        call = "return $this->objects->findAll([], _rbac: false);"
        for rel in ("lib/Migration/Version1.php", "lib/Repair/Seed.php", "lib/BackgroundJob/Sweep.php"):
            with self.subTest(rel=rel):
                found, _, summary = _run({rel: SERVICE % call})
                self.assertEqual(found, [])
                self.assertIn("1 allowed by place", summary)

    def test_admin_gated_controller_methods_are_allowed(self):
        ctrl = """<?php
namespace OCA\\Fx\\Controller;

class ThingController extends Controller
{
    #[AuthorizedAdminSetting(settings: Admin::class)]
    public function export(): JSONResponse
    {
        return new JSONResponse($this->objects->findAll([], _rbac: false));
    }

    public function reindex(): JSONResponse
    {
        return new JSONResponse($this->objects->findAll([], _rbac: false));
    }

    #[NoAdminRequired]
    public function mine(): JSONResponse
    {
        return new JSONResponse($this->objects->findAll([], _rbac: false));
    }
}
"""
        found, _, summary = _run({"lib/Controller/ThingController.php": ctrl})
        self.assertEqual(len(found), 1)
        self.assertIn("in mine()", found[0])
        self.assertIn("2 allowed by place", summary)


if __name__ == "__main__":
    unittest.main(verbosity=2)
