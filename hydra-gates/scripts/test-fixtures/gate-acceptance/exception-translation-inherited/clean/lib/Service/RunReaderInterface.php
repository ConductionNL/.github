<?php
/**
 * Run reader contract.
 *
 * @license EUPL-1.2
 * @copyright Conduction
 */

namespace OCA\Fx49\Service;

interface RunReaderInterface
{
	/**
	 * One run by id.
	 *
	 * @param int $id The run id.
	 *
	 * @return ?IdentifierRun The run, or null when none has this id
	 */
	public function find(int $id): ?IdentifierRun;
}
