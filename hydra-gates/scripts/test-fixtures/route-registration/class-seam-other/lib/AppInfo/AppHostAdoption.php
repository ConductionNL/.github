<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\Fixture\AppInfo;

/**
 * THE ONE LINE THIS PAIR DIFFERS BY: the constant names the app's OWN Bootstrap, not the engine's, so nothing aliases the generics and every absent controller must be reported.
 */
final class AppHostAdoption
{
    public const BOOTSTRAP_CLASS = 'OCA\\Fixture\\AppHost\\Bootstrap';

    public static function register($context, string $appId, array $classes = []): bool
    {
        $bootstrapClass = ($classes['bootstrap'] ?? self::BOOTSTRAP_CLASS);
        if (class_exists($bootstrapClass) === false) {
            return false;
        }

        $bootstrapClass::register(context: $context, appId: $appId);

        return true;
    }
}
