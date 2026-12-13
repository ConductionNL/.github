<?php
// SPDX-License-Identifier: EUPL-1.2
//
// The SAME app as store-plane-engine/, but its registrar imports a different
// class under the short name Bootstrap, which shadows the engine class: the
// call binds nothing, so every store route MUST be reported.
return [
    'routes' => [
        ['name' => 'widget#show', 'url' => '/api/widget', 'verb' => 'GET'],
        ['name' => 'store#search', 'url' => '/api/store/items', 'verb' => 'GET'],
        ['name' => 'store#install', 'url' => '/api/store/items/{slug}/install', 'verb' => 'POST'],
        ['name' => 'store#publish', 'url' => '/api/store/publish', 'verb' => 'POST'],
        // Bound by nothing: still a finding (anti-widening half).
        ['name' => 'gadget#run', 'url' => '/api/gadget', 'verb' => 'POST'],
    ],
];
