#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_write_symmetry (gate-141). Run with:

    python3 scripts/lib/test_check_write_symmetry.py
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
import check_write_symmetry as g  # noqa: E402

ROUTES = """<?php
return ['routes' => [
    ['name' => 'item#update', 'url' => '/items/{id}', 'verb' => 'PUT'],
    ['name' => 'item#patch', 'url' => '/items/{id}', 'verb' => 'PATCH'],
    ['name' => 'item#index', 'url' => '/items', 'verb' => 'GET'],
]];
"""

CLASS = """<?php
namespace OCA\\Fx\\Controller;

class ItemController extends Controller
{
    private const ALLOWED_FIELDS = ['title', 'notes'];
%s
}
"""

GUARDED_UPDATE = """
    #[NoAdminRequired]
    public function update(int $id): JSONResponse
    {
        $this->actionAuth->requireAction($this->user(), 'item.update');
        return new JSONResponse($this->items->update($id, $this->request->getParams()));
    }
"""


def _run(methods: str) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "appinfo").mkdir()
        (Path(d) / "appinfo" / "routes.php").write_text(ROUTES, encoding="utf-8")
        p = Path(d) / "ItemController.php"
        p.write_text(CLASS % methods, encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            g.main(["x", d, str(p)])
    lines = buf.getvalue().splitlines()
    return [ln for ln in lines if not ln.startswith("#")], lines[-1]


class WriteSymmetry(unittest.TestCase):
    def test_unguarded_sibling_is_reported(self):
        found, summary = _run(GUARDED_UPDATE + """
    #[NoAdminRequired]
    public function patch(int $id): JSONResponse
    {
        return new JSONResponse($this->items->patch($id, $this->request->getParams()));
    }
""")
        self.assertEqual(len(found), 1)
        self.assertIn("method=patch", found[0])
        self.assertIn("ItemController::update()", found[0])
        self.assertIn("checked 2 non-admin write(s)", summary)

    def test_an_allow_list_counts_as_a_guard(self):
        found, _ = _run(GUARDED_UPDATE + """
    #[NoAdminRequired]
    public function patch(int $id): JSONResponse
    {
        $data = array_intersect_key($this->request->getParams(), array_flip(self::ALLOWED_FIELDS));
        return new JSONResponse($this->items->patch($id, $data));
    }
""")
        self.assertEqual(found, [])

    def test_no_guard_anywhere_is_not_this_gate(self):
        found, summary = _run("""
    #[NoAdminRequired]
    public function update(int $id): JSONResponse
    {
        return new JSONResponse([]);
    }

    #[NoAdminRequired]
    public function patch(int $id): JSONResponse
    {
        return new JSONResponse([]);
    }
""")
        self.assertEqual(found, [])
        self.assertIn("0 finding(s)", summary)

    def test_reasoned_exclusion_clears_it_and_a_bare_one_does_not(self):
        for tag, expect in (("@write-symmetry exclude patch only toggles the read flag", 0),
                            ("@write-symmetry exclude", 1)):
            with self.subTest(tag=tag):
                found, _ = _run(GUARDED_UPDATE + """
    /**
     * %s
     */
    #[NoAdminRequired]
    public function patch(int $id): JSONResponse
    {
        return new JSONResponse([]);
    }
""" % tag)
                self.assertEqual(len(found), expect)

    def test_admin_sibling_is_not_compared(self):
        found, summary = _run(GUARDED_UPDATE + """
    #[AuthorizedAdminSetting(settings: Admin::class)]
    public function patch(int $id): JSONResponse
    {
        return new JSONResponse([]);
    }
""")
        self.assertEqual(found, [])
        self.assertIn("checked 1 non-admin write(s)", summary)

    def test_a_read_is_not_a_sibling_write(self):
        found, _ = _run(GUARDED_UPDATE + """
    #[NoAdminRequired]
    public function index(): JSONResponse
    {
        return new JSONResponse([]);
    }
""")
        self.assertEqual(found, [])

    def test_a_guard_in_a_comment_does_not_count(self):
        found, _ = _run(GUARDED_UPDATE + """
    #[NoAdminRequired]
    public function patch(int $id): JSONResponse
    {
        // $this->actionAuth->requireAction($this->user(), 'item.update');
        return new JSONResponse([]);
    }
""")
        self.assertEqual(len(found), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
