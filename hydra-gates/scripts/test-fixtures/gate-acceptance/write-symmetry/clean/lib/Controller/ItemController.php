<?php
/**
 * Fixture controller.
 *
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\WriteSymFx\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\Attribute\PublicPage;
use OCP\AppFramework\Http\JSONResponse;

/**
 * Fixture.
 */
class ItemController extends Controller
{
    /**
     * Full update, behind the action matrix.
     *
     * @param int $id The item.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    public function update(int $id): JSONResponse
    {
        $this->actionAuth->requireAction($this->userSession->getUser(), 'item.update');
        return new JSONResponse($this->items->update($id, $this->request->getParams()));
    }

    /**
     * Admin-only purge: guarded by its posture, never compared.
     *
     * @return JSONResponse
     */
    public function purge(): JSONResponse
    {
        return new JSONResponse($this->items->purge());
    }

    /**
     * Partial update.
     *
     * @param int $id The item.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    public function patch(int $id): JSONResponse
    {
        $this->actionAuth->requireAction($this->userSession->getUser(), 'item.update');
        return new JSONResponse($this->items->patch($id, $this->request->getParams()));
    }
}
