<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 */

namespace OCA\FixtureApp\Service;

/**
 * Keeps follow-up tasks in the app's own register.
 */
class FollowUpTaskService
{
    public function create(array $task): array
    {
        return $task;
    }
}
