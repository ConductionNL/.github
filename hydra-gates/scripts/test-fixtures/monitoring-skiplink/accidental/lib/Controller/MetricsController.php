<?php
// SPDX-License-Identifier: EUPL-1.2

namespace OCA\Fixture\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\TextPlainResponse;

/**
 * Metrics with no stated posture. Gate-30 does not select metrics routes
 * (hydra ADR-129 decision 3), so this must NOT appear in its log even in the
 * run where the health endpoint beside it is reported.
 *
 * Nothing in this file names an attribute, in prose or otherwise — a fixture
 * that quotes the pattern it is meant to defeat defeats itself instead (the
 * gate-56 lesson).
 */
class MetricsController extends Controller
{
    /**
     * GET /api/metrics — declarative Prometheus metrics.
     *
     * @return TextPlainResponse Prometheus text exposition 0.0.4.
     */
    #[NoCSRFRequired]
    public function index(): TextPlainResponse
    {
        return new TextPlainResponse($this->engine->render());
    }
}
