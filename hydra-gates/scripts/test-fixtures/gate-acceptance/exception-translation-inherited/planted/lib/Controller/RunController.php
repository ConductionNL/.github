<?php
/**
 * Run controller.
 *
 * @license EUPL-1.2
 * @copyright Conduction
 */

namespace OCA\Fx49\Controller;

use OCA\Fx49\Service\RunFinderInterface;
use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\JSONResponse;

class RunController extends Controller {
	public function __construct(
		private readonly RunFinderInterface $finder,
	) {
	}

	/**
	 * One run, or 404.
	 *
	 * @param int $run The run id.
	 *
	 * @return JSONResponse The run.
	 */
	public function show(int $run): JSONResponse {
		$found = $this->finder->find(id: $run);
		if ($found === null) {
			return new JSONResponse(['error' => 'not found'], 404);
		}
		return new JSONResponse($found);
	}
}
