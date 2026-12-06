<?php
/**
 * @license  EUPL-1.2
 * @copyright 2026 Conduction B.V.
 */

return [
    'routes' => [
        ['name' => 'item#update', 'url' => '/items/{id}', 'verb' => 'PUT'],\n        ['name' => 'item#patch', 'url' => '/items/{id}', 'verb' => 'PATCH'],\n        ['name' => 'item#purge', 'url' => '/items', 'verb' => 'DELETE'],\n    ],
];
