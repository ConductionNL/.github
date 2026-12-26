<?php
/**
 * Scope controller.
 *
 * @license EUPL-1.2
 * @copyright Conduction
 */

namespace OCA\Fx49\Controller;

use OCA\Other\Db\RegisterMapper;
use OCP\AppFramework\Controller;
use OCP\AppFramework\Http\JSONResponse;

class ScopeController extends Controller {
	public function __construct(
		private readonly RegisterMapper $registerMapper,
	) {
	}

	/**
	 * The registers in scope, or none when the lookup fails.
	 *
	 * @param int $register The register id.
	 *
	 * @return JSONResponse The registers.
	 */
	public function registers(int $register): JSONResponse {
		return new JSONResponse($this->orNothing(read: fn (): array => [$this->registerMapper->find($register)]));
	}

	/**
	 * Run a lookup, answering nothing when it fails.
	 *
	 * @param \Closure $read The lookup.
	 *
	 * @return array What it found.
	 */
	private function orNothing(\Closure $read): array {
		try {
			return $read();
		} catch (\Throwable $e) {
			return [];
		}
	}
}
