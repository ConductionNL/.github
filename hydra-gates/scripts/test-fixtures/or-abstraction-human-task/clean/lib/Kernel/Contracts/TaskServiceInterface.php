<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 */

namespace OCA\FixtureApp\Kernel\Contracts;

/**
 * Contract for the OpenRegister-backed action item writer.
 */
interface TaskServiceInterface
{
    public function create(array $item): array;
}
