<?php
/**
 * Fixture controller.
 *
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\ForeignActorFx\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\Attribute\PublicPage;
use OCP\AppFramework\Http\JSONResponse;

/**
 * Fixture.
 */
class GrantController extends Controller
{
    /**
     * Lists grants. A read, filtered by owner: never judged.
     *
     * @param string $ownerId The owner to filter on.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    public function index(string $ownerId = ''): JSONResponse
    {
        return new JSONResponse($this->grants->findAll($ownerId));
    }

    /**
     * Creates a grant in the name of $grantorId.
     *
     * @param string $grantorId Who grants.
     * @param string $granteeId Who receives; a counterparty, not an actor.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    public function create(string $grantorId, string $granteeId): JSONResponse
    {
        if ($grantorId !== $this->userSession->getUser()->getUID()) {
            return new JSONResponse([], 403);
        }
        return new JSONResponse($this->grants->create($grantorId, $granteeId));
    }
}
