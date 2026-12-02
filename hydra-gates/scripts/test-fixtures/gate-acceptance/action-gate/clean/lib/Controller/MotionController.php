<?php
/**
 * Motion controller.
 *
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\ActionGateFx\Controller;

use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\AppFramework\Http\JSONResponse;

/**
 * A read and a write, both open to every logged-in user.
 */
class MotionController extends Controller
{

    /**
     * Lists motions. A read: the missing action gate does not judge it.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    public function index(): JSONResponse
    {
        return new JSONResponse($this->motions->findAll());
    }

    /**
     * Submits a motion.
     *
     * @return JSONResponse
     */
    #[NoAdminRequired]
    public function submit(): JSONResponse
    {
        $this->actionAuth->requireAction($this->userSession->getUser(), 'motion.submit');
        return new JSONResponse($this->motions->submit($this->request->getParams()));
    }
}
