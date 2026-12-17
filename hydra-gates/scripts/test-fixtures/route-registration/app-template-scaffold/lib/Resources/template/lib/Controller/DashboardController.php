<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\Fixture\Resources\Template\Controller;

// Scaffold copied into generated apps; unrouted here by design. NOT a finding.
class DashboardController extends Controller
{
    #[NoAdminRequired]
    public function page(): TemplateResponse
    {
        return new TemplateResponse('fixture', 'index');
    }
}
