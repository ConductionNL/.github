<?php
// SPDX-License-Identifier: EUPL-1.2
//
// Only ping is routed. `gadget#run` has no route and must stay a finding.
// lib/Resources/template/ is a scaffold the app copies into new apps: its
// controllers are routed in the generated app, never in this one.
return [
    'routes' => [
        ['name' => 'ping#index', 'url' => '/api/ping', 'verb' => 'GET'],
    ],
];
