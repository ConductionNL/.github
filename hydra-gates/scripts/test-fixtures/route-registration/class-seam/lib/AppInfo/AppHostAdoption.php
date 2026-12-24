<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\Fixture\AppInfo;

/**
 * The engine Bootstrap named by a swappable constant and called through a variable (learniq). Its sibling class-seam-other/ differs ONLY in the constant.
 */
final class AppHostAdoption
{
    public const BOOTSTRAP_CLASS = 'OCA\\OpenRegister\\AppHost\\Bootstrap';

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
