#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_foreign_actor_create (gate-140). Run with:

    python3 scripts/lib/test_check_foreign_actor_create.py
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
import check_foreign_actor_create as g  # noqa: E402

ROUTES = """<?php
return ['routes' => [
    ['name' => 'grant#create', 'url' => '/grants', 'verb' => 'POST'],
    ['name' => 'grant#index', 'url' => '/grants', 'verb' => 'GET'],
]];
"""

CLASS = """<?php
namespace OCA\\Fx\\Controller;

class GrantController extends Controller
{
%s
}
"""


def _run(methods: str) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "appinfo").mkdir()
        (Path(d) / "appinfo" / "routes.php").write_text(ROUTES, encoding="utf-8")
        p = Path(d) / "GrantController.php"
        p.write_text(CLASS % methods, encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            g.main(["x", d, str(p)])
    lines = buf.getvalue().splitlines()
    return [ln for ln in lines if not ln.startswith("#")], lines[-1]


def _actors(found: list[str]) -> list[str]:
    return [f.split("actor=", 1)[1].split(" ", 1)[0] for f in found]


class ForeignActorCreate(unittest.TestCase):
    def test_unchecked_parameter_is_reported(self):
        found, summary = _run("""
    #[NoAdminRequired]
    public function create(string $grantorId, string $scope): JSONResponse
    {
        return new JSONResponse($this->grants->create($grantorId, $scope));
    }
""")
        self.assertEqual(_actors(found), ["grantorId"])
        self.assertIn("1 finding(s)", summary)

    def test_unchecked_get_param_and_array_key_are_reported(self):
        for read in ("$this->request->getParam('assigneeId')", "$data['ownerId']"):
            with self.subTest(read=read):
                found, _ = _run("""
    #[NoAdminRequired]
    public function create(): JSONResponse
    {
        $data = $this->request->getParams();
        return new JSONResponse($this->svc->create(%s));
    }
""" % read)
                self.assertEqual(len(found), 1)

    def test_compared_with_the_caller_passes(self):
        found, _ = _run("""
    #[NoAdminRequired]
    public function create(string $grantorId): JSONResponse
    {
        if ($grantorId !== $this->userSession->getUser()->getUID()) {
            return new JSONResponse([], 403);
        }
        return new JSONResponse($this->grants->create($grantorId));
    }
""")
        self.assertEqual(found, [])

    def test_compared_through_a_local_passes(self):
        found, _ = _run("""
    #[NoAdminRequired]
    public function create(): JSONResponse
    {
        $owner = (string)$this->request->getParam('ownerId');
        if ($owner !== $this->uid()) {
            return new JSONResponse([], 403);
        }
        return new JSONResponse([]);
    }
""")
        self.assertEqual(found, [])

    def test_a_role_check_passes(self):
        found, _ = _run("""
    #[NoAdminRequired]
    public function create(string $holderId): JSONResponse
    {
        $this->actionAuth->requireAction($this->user(), 'grant.create-for-others');
        return new JSONResponse($this->grants->create($holderId));
    }
""")
        self.assertEqual(found, [])

    def test_overwritten_from_the_session_passes(self):
        found, _ = _run("""
    #[NoAdminRequired]
    public function create(string $ownerId = ''): JSONResponse
    {
        $ownerId = $this->userSession->getUser()->getUID();
        return new JSONResponse($this->grants->create($ownerId));
    }
""")
        self.assertEqual(found, [])

    def test_counterparty_names_are_not_actors(self):
        found, _ = _run("""
    #[NoAdminRequired]
    public function create(string $granteeUserId, string $memberId): JSONResponse
    {
        return new JSONResponse($this->grants->create($granteeUserId, $memberId));
    }
""")
        self.assertEqual(found, [])

    def test_admin_postures_and_reads_are_not_judged(self):
        for head, name in (("#[AuthorizedAdminSetting(settings: Admin::class)]", "create"),
                           ("", "create"), ("#[NoAdminRequired]", "index")):
            with self.subTest(head=head, name=name):
                found, _ = _run("""
    %s
    public function %s(string $ownerId): JSONResponse
    {
        return new JSONResponse($this->grants->create($ownerId));
    }
""" % (head, name))
                self.assertEqual(found, [])

    def test_a_comparison_in_a_comment_does_not_count(self):
        found, _ = _run("""
    #[NoAdminRequired]
    public function create(string $ownerId): JSONResponse
    {
        // if ($ownerId !== $uid) refuse; see ticket
        return new JSONResponse($this->grants->create($ownerId));
    }
""")
        self.assertEqual(_actors(found), ["ownerId"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
