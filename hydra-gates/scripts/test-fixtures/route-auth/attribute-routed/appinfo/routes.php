<?php
// SPDX-License-Identifier: EUPL-1.2
// Fixture: widget's routes stay here; ReportController routes itself by
// attribute (#[FrontpageRoute]) and is in no line of this file.
return [
    'routes' => [
        ['name' => 'widget#show',   'url' => '/api/widgets/{id}', 'verb' => 'GET'],
        ['name' => 'widget#update', 'url' => '/api/widgets/{id}', 'verb' => 'PUT'],
    ],
];
