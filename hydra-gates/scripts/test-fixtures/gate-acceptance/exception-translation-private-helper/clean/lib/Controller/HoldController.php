<?php
/**
 * Hold controller.
 *
 * @license EUPL-1.2
 * @copyright Conduction
 */

namespace OCA\Fx49\Controller;

use OCA\Other\Db\RegisterMapper;
use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\JSONResponse;

class HoldController extends Controller {
	public function __construct(
		private readonly RegisterMapper $registerMapper,
	) {
	}

	/**
	 * Place a hold on a register.
	 *
	 * @param int $id The register id.
	 *
	 * @return JSONResponse The placed hold, or the failure.
	 */
	public function create(int $id): JSONResponse {
		try {
			return $this->place(id: $id);
		} catch (\Exception $e) {
			return new JSONResponse(['error' => 'Failed to place hold'], 500);
		}
	}

	/**
	 * Place the hold on the register the id names.
	 *
	 * @param int $id The register id.
	 *
	 * @return JSONResponse The placed hold.
	 */
	private function place(int $id): JSONResponse {
		return new JSONResponse(['register' => $this->registerMapper->find($id)]);
	}
}
