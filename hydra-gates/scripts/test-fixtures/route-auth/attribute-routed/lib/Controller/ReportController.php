<?php
// SPDX-License-Identifier: EUPL-1.2

namespace OCA\Fixture\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\JSONResponse;
use OCP\AppFramework\Http\Attribute\FrontpageRoute;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;

/**
 * Fixture controller — routed ONLY by attribute. `export` takes an id and
 * declares no auth posture: gate-5 MUST name it, although routes.php never does.
 */
class ReportController extends Controller
{
    #[NoAdminRequired]
    #[FrontpageRoute(verb: 'GET', url: '/api/reports')]
    public function index(): JSONResponse
    {
        return new JSONResponse([]);
    }

    #[FrontpageRoute(verb: 'POST', url: '/api/reports/{id}/export')]
    public function export(string $id): JSONResponse
    {
        return new JSONResponse(['id' => $id]);
    }
}
