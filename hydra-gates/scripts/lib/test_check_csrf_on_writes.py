#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for check_csrf_on_writes (gate-139). Run with:

    python3 scripts/lib/test_check_csrf_on_writes.py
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
import check_csrf_on_writes as g  # noqa: E402

ROUTES = """<?php
return ['routes' => [
    ['name' => 'hook#receive', 'url' => '/hook', 'verb' => 'POST'],
    ['name' => 'hook#show', 'url' => '/hook', 'verb' => 'GET'],
]];
"""

CLASS = """<?php
namespace OCA\\Fx\\Controller;

class HookController extends Controller
{
%s
}
"""


def _run(methods: str) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "appinfo").mkdir()
        (Path(d) / "appinfo" / "routes.php").write_text(ROUTES, encoding="utf-8")
        p = Path(d) / "HookController.php"
        p.write_text(CLASS % methods, encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = g.main(["x", d, str(p)])
    assert rc == 0
    lines = buf.getvalue().splitlines()
    return [ln for ln in lines if not ln.startswith("#")], lines[-1]


def _rules(findings: list[str]) -> list[str]:
    return [f.split("rule=", 1)[1].split(" ", 1)[0] for f in findings]


SIGNED_BODY = """
    {
        $sig = $this->request->getHeader('X-Signature');
        if (!hash_equals(hash_hmac('sha256', $this->raw(), $this->secret()), $sig)) {
            return new JSONResponse([], 401);
        }
        return new JSONResponse([]);
    }
"""


class CsrfOnWrites(unittest.TestCase):
    def test_session_write_without_csrf_is_reported(self):
        found, summary = _run("""
    #[NoAdminRequired]
    #[NoCSRFRequired]
    public function receive(): JSONResponse
    {
        $user = $this->userSession->getUser();
        return new JSONResponse($this->svc->save($user->getUID()));
    }
""")
        self.assertEqual(_rules(found), ["session-write-without-csrf"])
        self.assertIn("checked 1 write(s)", summary)
        self.assertIn("1 finding(s)", summary)

    def test_public_page_is_not_a_reason(self):
        found, _ = _run("""
    #[PublicPage]
    #[NoCSRFRequired]
    public function receive(): JSONResponse
    {
        return new JSONResponse($this->svc->save($this->request->getParams()));
    }
""")
        self.assertEqual(_rules(found), ["session-write-without-csrf"])

    def test_signed_write_with_a_comment_beside_the_attribute_passes(self):
        found, summary = _run("""
    #[PublicPage]
    #[NoCSRFRequired] // HMAC-SHA256 signature in X-Signature
    public function receive(): JSONResponse""" + SIGNED_BODY)
        self.assertEqual(found, [])
        self.assertIn("0 finding(s)", summary)

    def test_docblock_tag_with_reason_passes(self):
        found, _ = _run("""
    /**
     * @PublicPage
     * @NoCSRFRequired webhook, verified by its HMAC signature
     */
    public function receive(): JSONResponse""" + SIGNED_BODY)
        self.assertEqual(found, [])

    def test_signed_write_without_the_comment_is_reported(self):
        found, _ = _run("""
    #[PublicPage]
    #[NoCSRFRequired]
    public function receive(): JSONResponse""" + SIGNED_BODY)
        self.assertEqual(_rules(found), ["csrf-exemption-not-explained"])

    def test_a_comment_is_not_a_verification(self):
        found, _ = _run("""
    #[PublicPage]
    #[NoCSRFRequired] // HMAC signature
    public function receive(): JSONResponse
    {
        // hash_equals(hash_hmac(...)) happens upstream, trust me
        return new JSONResponse([]);
    }
""")
        self.assertEqual(_rules(found), ["session-write-without-csrf"])

    def test_verification_in_a_helper_one_frame_down_counts(self):
        found, _ = _run("""
    #[PublicPage]
    #[NoCSRFRequired] // bearer token, checked in verify()
    public function receive(): JSONResponse
    {
        $this->verify();
        return new JSONResponse([]);
    }

    private function verify(): void
    {
        $auth = $this->request->getHeader('Authorization');
        if (str_starts_with($auth, 'Bearer ') === false) {
            throw new \\RuntimeException('no');
        }
    }
""")
        self.assertEqual(found, [])

    def test_a_get_is_never_judged(self):
        found, summary = _run("""
    #[NoAdminRequired]
    #[NoCSRFRequired]
    public function show(): JSONResponse
    {
        return new JSONResponse([]);
    }
""")
        self.assertEqual(found, [])
        self.assertIn("checked 0 write(s)", summary)

    def test_a_write_that_keeps_csrf_is_not_judged(self):
        found, summary = _run("""
    #[NoAdminRequired]
    public function receive(): JSONResponse
    {
        return new JSONResponse([]);
    }
""")
        self.assertEqual(found, [])
        self.assertIn("checked 0 write(s)", summary)


if __name__ == "__main__":
    unittest.main(verbosity=2)
