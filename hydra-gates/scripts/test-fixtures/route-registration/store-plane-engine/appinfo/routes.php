<?php
// SPDX-License-Identifier: EUPL-1.2
//
// OpenRegister's own shape (flow-engine-unification 7.2): the engine is its
// own store-plane adopter. Its registrar lives in the engine's AppHost
// namespace and calls Bootstrap::aliasStoreController() unqualified, with no
// `use` line, because the short name already IS the engine's class.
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
