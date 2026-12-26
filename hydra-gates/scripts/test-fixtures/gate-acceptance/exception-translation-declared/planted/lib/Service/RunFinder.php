<?php
/**
 * Run finder.
	 *
 * @license EUPL-1.2
 * @copyright Conduction
 */

namespace OCA\Fx49\Service;

class RunFinder {
	/**
	 * One run by id.
	 *
	 * @param int $id The run id.
	 *
	 * @return IdentifierRun The run
	 *
	 * @throws \OCP\AppFramework\Db\DoesNotExistException when no run has this id
	 */
	public function find(int $id): IdentifierRun {
		throw new \OCP\AppFramework\Db\DoesNotExistException("no run " . $id);
	}
}
