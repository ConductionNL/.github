<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 */

declare(strict_types=1);

return [
    'routes' => [
        ['name' => 'decision#approve', 'url' => '/api/decisions/{id}/approve', 'verb' => 'POST'],
    ],
];
