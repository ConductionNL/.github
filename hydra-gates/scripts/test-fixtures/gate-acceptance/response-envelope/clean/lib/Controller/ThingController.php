<?php

/**
 * Fixture controller returning the ADR-130 Decision 6 shape.
 *
 * @copyright 2026 Conduction B.V. <info@conduction.nl>
 * @license   EUPL-1.2
 */

declare(strict_types=1);

namespace OCA\Fixture\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http;
use OCP\AppFramework\Http\JSONResponse;
use OCP\IL10N;
use OCP\IRequest;

class ThingController extends Controller
{
    public function __construct(IRequest $request, private readonly IL10N $l10n)
    {
        parent::__construct('fixture', $request);
    }

    public function show(string $id): JSONResponse
    {
        if ($id === '') {
            return new JSONResponse(
                ['message' => $this->l10n->t('Thing not found'), 'error' => 'thing-not-found'],
                Http::STATUS_NOT_FOUND,
            );
        }

        return new JSONResponse(['id' => $id, 'title' => 'A thing']);
    }
}
