<?php
// SPDX-License-Identifier: EUPL-1.2
//
// learniq's shape: the AppHost canonical names written out as literals, and
// the engine's Bootstrap called through a class-name seam (see
// lib/AppInfo/AppHostAdoption.php). None of the AppHost controllers exists
// here.
return [
    'routes' => [
        ['name' => 'widget#show', 'url' => '/api/widget', 'verb' => 'GET'],
        ['name' => 'health#index', 'url' => '/api/health', 'verb' => 'GET'],
        ['name' => 'metrics#index', 'url' => '/api/metrics', 'verb' => 'GET'],
        ['name' => 'preferences#getPreference', 'url' => '/api/preferences/{key}', 'verb' => 'GET'],
        // NOT an AppHost generic and bound by nothing: the anti-widening half.
        ['name' => 'gadget#run', 'url' => '/api/gadget', 'verb' => 'POST'],
    ],
];
