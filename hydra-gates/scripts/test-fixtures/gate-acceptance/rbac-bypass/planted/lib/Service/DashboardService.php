<?php
/**
 * Dashboard counts.
 *
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\RbacBypassFx\Service;

/**
 * Fixture service.
 */
class DashboardService
{
    /**
     * Counts open items across tenants.
     *
     * @return array
     */
    public function counts(): array
    {
        // findAll(_rbac: false) needs a reason, and this comment is not one.
        return $this->objects->findAll(
            ['status' => 'open'],
            _rbac: false,
            _multitenancy: false
        );
    }
}
