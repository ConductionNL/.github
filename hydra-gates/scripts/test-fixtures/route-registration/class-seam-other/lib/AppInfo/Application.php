<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\Fixture\AppInfo;

class Application
{
    public function register($context): void
    {
        AppHostAdoption::register($context, 'fixture');
    }
}
