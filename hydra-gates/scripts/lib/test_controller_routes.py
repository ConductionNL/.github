#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for controller_routes, the route-verb and method reader the ADR-132
write-path gates share. Run with:

    python3 scripts/lib/test_controller_routes.py
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controller_routes as cr  # noqa: E402

ROUTES = """<?php
return [
    'resources' => [
        'note' => ['url' => '/notes'],
        'note_api' => ['url' => '/api/notes', 'defaults' => ['x' => ['y' => 1]]],
    ],
    'routes' => [
        ['name' => 'page#index', 'url' => '/', 'verb' => 'GET'],
        ['name' => 'motion#submit', 'url' => '/motions', 'verb' => 'POST'],
        [
            'name' => 'motion#update_title',
            'url' => '/motions/{id}',
            'verb' => 'PATCH',
            'requirements' => ['id' => '[0-9]+'],
        ],
        ['name' => 'motion#show', 'url' => '/motions/{id}'],
        // ['name' => 'motion#ghost', 'url' => '/ghost', 'verb' => 'DELETE'],
    ],
    'ocs' => [
        ['name' => 'motion_api#vote', 'url' => '/api/v1/motions/{id}/vote', 'verb' => 'PUT'],
    ],
];
"""

CONTROLLER = """<?php
namespace OCA\\Fx\\Controller;

/**
 * A class docblock that mentions function names: function decoy() { }.
 */
class MotionController extends Controller
{
    /**
     * Submit; the docblock says {braces} and `#[PublicPage]` in prose.
     */
    #[NoAdminRequired]
    #[NoCSRFRequired] // HMAC signature
    public function submit(string $ownerId): JSONResponse
    {
        $x = '{ not a brace';
        $this->helper();
        return new JSONResponse([]);
    }

    /**
     * @NoAdminRequired
     */
    #[ApiRoute(
        verb: 'DELETE',
        url: '/api/motions/{id}'
    )]
    public function purge(int $id): JSONResponse
    {
        // $this->actionAuth->requireAction($u, 'x');
        return new JSONResponse([]);
    }

    #[AuthorizedAdminSetting(settings: \\OCA\\Fx\\Settings\\Admin::class)]
    public function updateTitle(): JSONResponse
    {
        return new JSONResponse([]);
    }

    private function helper(): void
    {
        $this->actionAuth->requireAction($u, 'motion.submit');
    }
}
"""


class RouteVerbs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "appinfo").mkdir()
        (root / "appinfo" / "routes.php").write_text(ROUTES, encoding="utf-8")
        self.verbs = cr.route_verbs(str(root))

    def tearDown(self):
        self.tmp.cleanup()

    def test_explicit_verbs(self):
        self.assertEqual(self.verbs[("MotionController", "submit")], {"POST"})
        self.assertEqual(self.verbs[("PageController", "index")], {"GET"})

    def test_multi_line_entry_and_snake_case_action(self):
        self.assertEqual(self.verbs[("MotionController", "updatetitle")], {"PATCH"})

    def test_missing_verb_defaults_to_get(self):
        self.assertEqual(self.verbs[("MotionController", "show")], {"GET"})

    def test_commented_route_is_absent(self):
        self.assertNotIn(("MotionController", "ghost"), self.verbs)

    def test_ocs_entries_and_snake_case_controller(self):
        self.assertEqual(self.verbs[("MotionApiController", "vote")], {"PUT"})

    def test_resources_get_the_implicit_verbs(self):
        self.assertEqual(self.verbs[("NoteController", "create")], {"POST"})
        self.assertEqual(self.verbs[("NoteController", "destroy")], {"DELETE"})
        self.assertEqual(self.verbs[("NoteApiController", "update")], {"PUT"})
        self.assertNotIn(("XController", "create"), self.verbs)

    def test_no_route_file_means_no_routes(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cr.route_verbs(d), {})


class Methods(unittest.TestCase):
    def setUp(self):
        self.methods = {m.name: m for m in cr.methods(CONTROLLER)}

    def test_finds_every_method_and_no_docblock_decoy(self):
        self.assertEqual(set(self.methods), {"submit", "purge", "updateTitle", "helper"})

    def test_heads_belong_to_their_own_method(self):
        self.assertTrue(self.methods["submit"].has("NoAdminRequired"))
        self.assertTrue(self.methods["submit"].has("NoCSRFRequired"))
        self.assertFalse(self.methods["submit"].has("PublicPage"))
        self.assertTrue(self.methods["purge"].has("NoAdminRequired"))
        self.assertFalse(self.methods["purge"].has("NoCSRFRequired"))
        self.assertTrue(self.methods["updateTitle"].has("AuthorizedAdminSetting"))
        self.assertFalse(self.methods["updateTitle"].has("NoAdminRequired"))

    def test_multi_line_route_attribute_gives_its_verb(self):
        self.assertEqual(self.methods["purge"].attr_verbs, {"DELETE"})

    def test_body_blanks_comments_and_keeps_strings(self):
        self.assertNotIn("requireAction", self.methods["purge"].body)
        self.assertIn("'{ not a brace'", self.methods["submit"].body)

    def test_surface_reaches_one_frame_down(self):
        surface = cr.surface(self.methods["submit"], self.methods)
        self.assertIn("requireAction", surface)

    def test_visibility(self):
        self.assertEqual(self.methods["helper"].visibility, "private")
        self.assertEqual(self.methods["submit"].visibility, "public")

    def test_routed_methods_joins_routes_and_attributes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "appinfo").mkdir()
            (root / "appinfo" / "routes.php").write_text(ROUTES, encoding="utf-8")
            path = root / "MotionController.php"
            path.write_text(CONTROLLER, encoding="utf-8")
            cls, routed, _by = cr.routed_methods(str(path), cr.route_verbs(d))
        self.assertEqual(cls, "MotionController")
        got = {m.name: v for m, v in routed}
        self.assertEqual(got, {"submit": {"POST"}, "purge": {"DELETE"}, "updateTitle": {"PATCH"}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
