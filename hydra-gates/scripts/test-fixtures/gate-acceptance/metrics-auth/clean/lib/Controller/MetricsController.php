<?php
// SPDX-License-Identifier: EUPL-1.2

namespace OCA\MaFixture\Controller;

use OCA\OpenRegister\AppHost\Observability\MetricsAccessGuard;
use OCP\AppFramework\Controller;
use OCP\AppFramework\Http;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\Attribute\PublicPage;
use OCP\AppFramework\Http\TextPlainResponse;

class MetricsController extends Controller
{
    public function __construct(
        private readonly ?MetricsAccessGuard $accessGuard = null,
    ) {
    }

    /**
     * GET /api/metrics, the shape of openregister's GenericMetricsController.
     *
     * @return TextPlainResponse
     */
    #[PublicPage]
    #[NoCSRFRequired]
    public function index(): TextPlainResponse
    {
        $status = Http::STATUS_FORBIDDEN;
        if ($this->accessGuard !== null) {
            $status = $this->accessGuard->decide(appId: 'mafixture', request: $this->request);
        }

        if ($status !== Http::STATUS_OK) {
            return new TextPlainResponse('Forbidden', $status);
        }

        return new TextPlainResponse($this->engine->render());
    }

    /**
     * GET /api/metrics/detail. No #[PublicPage] here: admin-only by default.
     *
     * @return TextPlainResponse
     */
    #[NoCSRFRequired]
    public function detail(): TextPlainResponse
    {
        return new TextPlainResponse($this->engine->detail());
    }
}
