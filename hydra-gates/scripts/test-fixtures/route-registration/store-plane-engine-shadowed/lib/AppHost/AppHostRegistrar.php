<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\OpenRegister\AppHost;

// Shadows the engine class: Bootstrap below is NOT the engine.
use OCA\Fixture\Legacy\Bootstrap;

/**
 * Mirrors openregister lib/AppHost/AppHostRegistrar.php: same namespace as the
 * engine's Bootstrap, so the call below needs no import.
 */
final class AppHostRegistrar
{
    public static function aliasOwnStoreController($context): void
    {
        Bootstrap::aliasStoreController(
            context: $context,
            appId: 'openregister',
            controllerNs: 'OCA\OpenRegister\Controller'
        );
    }
}
