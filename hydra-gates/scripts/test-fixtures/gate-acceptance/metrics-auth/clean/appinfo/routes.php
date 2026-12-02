<?php
// SPDX-License-Identifier: EUPL-1.2
return [
    'routes' => [
        ['name' => 'metrics#index', 'url' => '/api/metrics', 'verb' => 'GET'],
        ['name' => 'metrics#detail', 'url' => '/api/metrics/detail', 'verb' => 'GET'],
    ],
];
