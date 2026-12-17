<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 */

namespace OCA\FixtureApp\Service;

use OCA\OpenRegister\Service\Task\TaskService;

/**
 * Writes action items through OpenRegister's task entity.
 */
class ActionItemWriter
{
    public function __construct(private readonly TaskService $taskService)
    {
    }

    public function create(array $item): array
    {
        return $this->taskService->create($item);
    }
}
