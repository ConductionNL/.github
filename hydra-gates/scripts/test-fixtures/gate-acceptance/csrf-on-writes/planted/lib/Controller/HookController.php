<?php
/**
 * Fixture controller.
 *
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\CsrfWritesFx\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\AppFramework\Http\Attribute\NoCSRFRequired;
use OCP\AppFramework\Http\Attribute\PublicPage;
use OCP\AppFramework\Http\JSONResponse;

/**
 * Fixture.
 */
class HookController extends Controller
{
    /**
     * A session-authenticated write that dropped its CSRF check.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    #[NoCSRFRequired]
    public function save(): JSONResponse
    {
        return new JSONResponse($this->items->save($this->request->getParams()));
    }

    /**
     * A webhook. It verifies its own HMAC signature, so it may skip CSRF.
     *
     * @return JSONResponse
     */
    #[PublicPage]
    #[NoCSRFRequired] // HMAC-SHA256 signature in X-Signature, verified below
    public function receive(): JSONResponse
    {
        $sig = (string)$this->request->getHeader('X-Signature');
        if (hash_equals(hash_hmac('sha256', $this->raw(), $this->secret()), $sig) === false) {
            return new JSONResponse([], 401);
        }
        return new JSONResponse([]);
    }

    /**
     * A read: never judged.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    #[NoCSRFRequired]
    public function show(): JSONResponse
    {
        return new JSONResponse([]);
    }
}
