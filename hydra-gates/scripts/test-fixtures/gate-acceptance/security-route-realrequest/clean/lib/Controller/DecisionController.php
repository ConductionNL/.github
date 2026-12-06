<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 */

declare(strict_types=1);

namespace OCA\RoutePlant\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\AppFramework\Http\JSONResponse;

class DecisionController extends Controller
{
    /**
     * Approve a decision as its chair.
     */
    #[NoAdminRequired]
    public function approve(string $id): JSONResponse
    {
        return new JSONResponse(['id' => $id, 'status' => 'approved']);
    }
}
