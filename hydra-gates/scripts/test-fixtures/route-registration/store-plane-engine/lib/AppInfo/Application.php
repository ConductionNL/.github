<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\Fixture\AppInfo;

use OCA\OpenRegister\AppHost\AppHostRegistrar;

class Application
{
    public function register($context): void
    {
        AppHostRegistrar::aliasOwnStoreController(context: $context);
    }
}
