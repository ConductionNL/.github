<?php
// SPDX-License-Identifier: EUPL-1.2

namespace OCA\MaFixture\Controller;

use OCA\OpenRegister\AppHost\Observability\MetricsAccessGuard;
use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\Attribute\PublicPage;
use OCP\AppFramework\Http\TextPlainResponse;

class MetricsController extends Controller
{
    public function __construct(
        private readonly MetricsAccessGuard $accessGuard,
    ) {
    }

    /**
     * GET /api/metrics, public, renders before the guard decides.
     *
     * @return TextPlainResponse
     */
    #[PublicPage]
    #[NoCSRFRequired]
    public function index(): TextPlainResponse
    {
        $body = $this->engine->render();
        $this->accessGuard->decide(appId: 'mafixture', request: $this->request);
        return new TextPlainResponse($body);
    }

    /**
     * GET /api/metrics/detail, open to any user, never asks the guard.
     *
     * @NoAdminRequired
     *
     * @return TextPlainResponse
     */
    public function detail(): TextPlainResponse
    {
        return new TextPlainResponse($this->engine->detail());
    }
}
