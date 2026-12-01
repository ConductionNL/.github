<?php
/**
 * A migration may bypass RBAC without a reason.
 *
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\RbacBypassFx\Migration;

/**
 * Fixture migration.
 */
class Version1000Date20260101
{
    /**
     * Reads every object.
     *
     * @return array
     */
    public function all(): array
    {
        return $this->objects->findAll([], _rbac: false, _multitenancy: false);
    }
}
