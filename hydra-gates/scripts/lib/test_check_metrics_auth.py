#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Tests for gate-133 metrics-auth (ADR-129 decision 3).

The first class is the control: the shape the fleet ships today, a public
metrics method that renders straight away, must be flagged. The second clears
openregister's engine-owned GenericMetricsController, whose first statement is
a literal default and whose first call is the guard.
"""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest

from check_metrics_auth import guard_first, guard_names, main, method_body, metrics_routes, exposure


def _ctrl(attrs: str, body: str, ctor: str = '') -> str:
    return '''<?php
namespace OCA\\Fx\\Controller;

class MetricsController extends Controller
{
%s
    /**
     * GET /api/metrics.
     */
%s
    public function index(): TextPlainResponse
    {
%s
    }
}
''' % (ctor, attrs, body)


GUARD_CTOR = '''    public function __construct(
        private readonly ?MetricsAccessGuard $accessGuard = null,
    ) {
    }
'''

ENGINE_BODY = '''        $status = Http::STATUS_FORBIDDEN;
        if ($this->accessGuard !== null) {
            $status = $this->accessGuard->decide(appId: $this->appName, request: $this->request);
        }
        if ($status !== Http::STATUS_OK) {
            return $this->refusal(status: $status);
        }
        return new TextPlainResponse($this->engine->render());'''


def _judge(src: str):
    _line, block, body = method_body(src, 'index')
    return exposure(block), guard_first(body, guard_names(src))


class PublicWithoutGuardFails(unittest.TestCase):
    def test_pg_public_page_rendering_first_is_flagged(self):
        markers, (ok, what) = _judge(_ctrl('    #[PublicPage]\n    #[NoCSRFRequired]',
                                           '        return new TextPlainResponse($this->engine->render());'))
        self.assertEqual(markers, ['#[PublicPage]'])
        self.assertFalse(ok)
        self.assertIn('new TextPlainResponse', what)

    def test_pg_annotation_form_is_exposure_too(self):
        src = _ctrl('', '        return new TextPlainResponse("");').replace(
            '     * GET /api/metrics.', '     * GET /api/metrics.\n     *\n     * @NoAdminRequired')
        markers, (ok, _what) = _judge(src)
        self.assertEqual(markers, ['@NoAdminRequired'])
        self.assertFalse(ok)

    def test_pg_guard_called_second_is_flagged(self):
        body = '''        $text = $this->engine->render();
        $this->accessGuard->decide(appId: 'fx', request: $this->request);
        return new TextPlainResponse($text);'''
        _m, (ok, what) = _judge(_ctrl('    #[PublicPage]', body, GUARD_CTOR))
        self.assertFalse(ok)
        self.assertIn('render', what)

    def test_pg_guard_named_only_in_a_comment_is_flagged(self):
        body = '''        // MetricsAccessGuard decides elsewhere.
        return new TextPlainResponse($this->engine->render());'''
        _m, (ok, _what) = _judge(_ctrl('    #[PublicPage]', body))
        self.assertFalse(ok)

    def test_pg_empty_body_is_flagged(self):
        _m, (ok, what) = _judge(_ctrl('    #[NoAdminRequired]', ''))
        self.assertFalse(ok)
        self.assertIn('no call', what)


class GuardFirstPasses(unittest.TestCase):
    def test_gf_the_engine_shape_passes(self):
        markers, (ok, _what) = _judge(_ctrl('    #[PublicPage]\n    #[NoCSRFRequired]', ENGINE_BODY, GUARD_CTOR))
        self.assertEqual(markers, ['#[PublicPage]'])
        self.assertTrue(ok)

    def test_gf_a_static_guard_call_passes(self):
        body = '''        if (MetricsAccessGuard::refuses($this->request) === true) {
            return new TextPlainResponse('', 403);
        }'''
        _m, (ok, _what) = _judge(_ctrl('    #[PublicPage]', body))
        self.assertTrue(ok)

    def test_gf_no_marker_means_admin_only(self):
        markers, _verdict = _judge(_ctrl('    #[NoCSRFRequired]', '        return new TextPlainResponse("");'))
        self.assertEqual(markers, [])

    def test_gf_prose_about_the_marker_is_not_a_marker(self):
        src = _ctrl('    #[NoCSRFRequired]', '        return new TextPlainResponse("");').replace(
            '     * GET /api/metrics.', '     * GET /api/metrics. No #[PublicPage] here on purpose.')
        markers, _verdict = _judge(src)
        self.assertEqual(markers, [])


class RouteSelection(unittest.TestCase):
    ROUTES = '''<?php
return [
    'routes' => [
        ['name' => 'metrics#index', 'url' => '/api/metrics', 'verb' => 'GET'],
        ['name' => 'metrics#detail', 'url' => '/api/metrics/{name}', 'verb' => 'GET'],
        ['name' => 'admin#isolationMetrics', 'url' => '/api/admin/isolation-metrics', 'verb' => 'GET'],
        ['name' => 'health#index', 'url' => '/api/health', 'verb' => 'GET'],
        ['name' => 'AppHost\\Controller\\GenericMetrics#index',
            'url' => '/api/metricsx', 'verb' => 'GET'],
    ],
];
'''

    def test_rs_only_routes_under_api_metrics_are_selected(self):
        got = metrics_routes(self.ROUTES)
        self.assertEqual([(c, m) for c, m, _u in got], [('metrics', 'index'), ('metrics', 'detail')])


class Exits(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, 'appinfo'))
        os.makedirs(os.path.join(self.root, 'lib', 'Controller'))
        with open(os.path.join(self.root, 'appinfo', 'info.xml'), 'w') as fh:
            fh.write('<info><namespace>Fx</namespace></info>')

    def tearDown(self):
        shutil.rmtree(self.root)

    def _routes(self, name):
        with open(os.path.join(self.root, 'appinfo', 'routes.php'), 'w') as fh:
            fh.write("<?php return ['routes' => [['name' => '%s', 'url' => '/api/metrics', 'verb' => 'GET']]];" % name)

    def _controller(self, src):
        with open(os.path.join(self.root, 'lib', 'Controller', 'MetricsController.php'), 'w') as fh:
            fh.write(src)

    def test_ex_no_routes_file_is_not_applicable(self):
        self.assertEqual(main(['x', self.root]), 4)

    def test_ex_controller_elsewhere_is_not_judged(self):
        self._routes('AppHost\\\\Controller\\\\GenericMetrics#index')
        self.assertEqual(main(['x', self.root]), 5)

    def test_ex_public_without_guard_fails(self):
        self._routes('metrics#index')
        self._controller(_ctrl('    #[PublicPage]', '        return new TextPlainResponse("");'))
        self.assertEqual(main(['x', self.root]), 1)

    def test_ex_guard_first_passes(self):
        self._routes('metrics#index')
        self._controller(_ctrl('    #[PublicPage]', ENGINE_BODY, GUARD_CTOR))
        self.assertEqual(main(['x', self.root]), 0)


if __name__ == '__main__':
    unittest.main()
