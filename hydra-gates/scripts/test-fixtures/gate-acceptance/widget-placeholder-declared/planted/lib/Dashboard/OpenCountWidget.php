<?php

/**
 * A counter widget that declares no placeholder shape.
 *
 * @license EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

declare(strict_types=1);

namespace OCA\Thing\Dashboard;

class OpenCountWidget extends BaseWidget {
	public function getId(): string {
		return 'thing-open-count';
	}
}
