#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for attribute_routes.py: every assertion that a route is found has a
neighbour where the same text must NOT count (a comment, a component
directory, a non-route attribute), so the reader cannot pass by finding
everything or nothing."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import attribute_routes as ar  # noqa: E402

CTRL = """<?php
namespace OCA\\Demo\\Controller;

use OCP\\AppFramework\\Http\\Attribute\\ApiRoute;
use OCP\\AppFramework\\Http\\Attribute\\FrontpageRoute;
use OCP\\AppFramework\\Http\\Attribute\\NoAdminRequired;
use OCP\\AppFramework\\Http\\Attribute\\Route;

class GadgetController extends Controller {
    #[NoAdminRequired]
    #[FrontpageRoute(verb: 'GET', url: '/api/gadgets/{id}', requirements: ['id' => '[0-9]+'])]
    public function show(int $id): JSONResponse {}

    #[NoAdminRequired, FrontpageRoute(verb: 'post', url: '/api/gadgets')]
    #[FrontpageRoute(verb: 'POST', url: '/api/v1/gadgets')]
    public function create(): JSONResponse {}

    #[ApiRoute('DELETE', '/gadgets/{id}')]
    public function destroy(int $id): DataResponse {}

    #[\\OCP\\AppFramework\\Http\\Attribute\\Route(Route::TYPE_FRONTPAGE, verb: 'PUT', url: '/api/gadgets/{id}')]
    public function update(int $id): JSONResponse {}

    // #[FrontpageRoute(verb: 'GET', url: '/api/commented')]
    /** #[FrontpageRoute(verb: 'GET', url: '/api/docblock')] */
    public function commented(): JSONResponse {}

    #[NoAdminRequired]
    public function unrouted(#[\\SensitiveParameter] string $secret): JSONResponse {}
}
"""

COMPONENT = """<?php
namespace OCA\\Demo\\Search\\Controller;
class FinderController {
    #[FrontpageRoute(verb: 'GET', url: '/api/find')]
    public function find() {}
}
"""


class ParseTest(unittest.TestCase):
    def test_reads_every_attribute_form(self):
        got = [(m, t, v, u) for m, _l, t, v, u in ar.routes_in_source(CTRL)]
        self.assertEqual(got, [
            ("show", "routes", "GET", "/api/gadgets/{id}"),
            ("create", "routes", "POST", "/api/gadgets"),
            ("create", "routes", "POST", "/api/v1/gadgets"),
            ("destroy", "ocs", "DELETE", "/gadgets/{id}"),
            ("update", "routes", "PUT", "/api/gadgets/{id}"),
        ])

    def test_comment_is_not_a_route(self):
        names = {m for m, *_ in ar.routes_in_source(CTRL)}
        self.assertNotIn("commented", names)
        self.assertNotIn("unrouted", names)

    def test_url_with_double_slash_survives_comment_blanking(self):
        src = "<?php class AController { #[FrontpageRoute(verb: 'GET', url: '/x//y')] public function a() {} }"
        self.assertEqual([u for *_x, u in ar.routes_in_source(src)], ["/x//y"])


class CliTest(unittest.TestCase):
    def _app(self):
        root = tempfile.mkdtemp()
        os.makedirs(os.path.join(root, "lib", "Controller", "Sub"))
        os.makedirs(os.path.join(root, "lib", "Search", "Controller"))
        with open(os.path.join(root, "lib", "Controller", "GadgetController.php"), "w") as fh:
            fh.write(CTRL)
        # Same attributes, but where Nextcloud never looks.
        with open(os.path.join(root, "lib", "Controller", "Sub", "DeepController.php"), "w") as fh:
            fh.write(COMPONENT.replace("Finder", "Deep"))
        with open(os.path.join(root, "lib", "Search", "Controller", "FinderController.php"), "w") as fh:
            fh.write(COMPONENT)
        with open(os.path.join(root, "lib", "Controller", "Helper.php"), "w") as fh:
            fh.write(COMPONENT.replace("FinderController", "Helper"))
        return root

    def _run(self, *args):
        p = subprocess.run([sys.executable, os.path.join(HERE, "attribute_routes.py"), *args],
                           capture_output=True, text=True, check=True)
        return p.stdout, p.stderr

    def test_only_registered_controllers_count(self):
        out, err = self._run(self._app(), "--pairs", "--lcfirst")
        self.assertEqual(out.splitlines(), [
            "gadget#create", "gadget#destroy", "gadget#show", "gadget#update",
            "# attribute routes 5 in 1 controller file(s)",
        ])
        self.assertIn("lib/Search/Controller/FinderController.php", err)
        self.assertIn("lib/Controller/Sub/DeepController.php", err)

    def test_name_keeps_class_case_without_lcfirst(self):
        out, _ = self._run(self._app())
        self.assertTrue(out.startswith("Gadget#show\troutes\tGET\t/api/gadgets/{id}\tlib/Controller/GadgetController.php:"))

    def test_no_controller_dir_is_a_finished_empty_run(self):
        out, _ = self._run(tempfile.mkdtemp())
        self.assertEqual(out.strip(), "# attribute routes 0 in 0 controller file(s)")


class CheckerSeamTest(unittest.TestCase):
    """The checkers that parse routes.php themselves also see attribute routes,
    and still do not see an attribute Nextcloud never reads."""

    def _app(self):
        root = tempfile.mkdtemp()
        os.makedirs(os.path.join(root, "appinfo"))
        os.makedirs(os.path.join(root, "lib", "Controller"))
        os.makedirs(os.path.join(root, "lib", "Search", "Controller"))
        with open(os.path.join(root, "appinfo", "routes.php"), "w") as fh:
            fh.write("<?php return ['routes' => [['name' => 'widget#show', 'url' => '/api/widgets/{id}', 'verb' => 'GET']]];")
        with open(os.path.join(root, "lib", "Controller", "GadgetController.php"), "w") as fh:
            fh.write(CTRL)
        with open(os.path.join(root, "lib", "Search", "Controller", "FinderController.php"), "w") as fh:
            fh.write(COMPONENT)
        return root

    def test_contract_coverage_url_table(self):
        from pathlib import Path
        import check_contract_coverage as ccc
        urls = ccc.parse_route_urls(Path(self._app()) / "appinfo" / "routes.php")
        self.assertEqual(urls["widget#show"], ["/api/widgets/{id}"])
        self.assertEqual(urls["gadget#create"], ["/api/gadgets", "/api/v1/gadgets"])
        self.assertNotIn("finder#find", urls)

    def test_orphaned_write_capability_seam(self):
        import check_orphaned_write_capability as owc
        seam = owc._build_route_seam(self._app())
        self.assertIn(("WidgetController", "show"), seam)
        self.assertIn(("GadgetController", "update"), seam)
        self.assertNotIn(("GadgetController", "commented"), seam)
        self.assertNotIn(("FinderController", "find"), seam)

    def test_sig_file_floor_route_parameters(self):
        import sig_file_floor as sff
        routes = sff.Routes(self._app())
        self.assertEqual(routes.paths_of("GadgetController", "show"), [{"id"}])
        self.assertEqual(routes.paths_of("WidgetController", "show"), [{"id"}])
        self.assertEqual(routes.paths_of("FinderController", "find"), [])


if __name__ == "__main__":
    unittest.main()
