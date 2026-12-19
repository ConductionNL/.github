<?php
// SPDX-License-Identifier: EUPL-1.2
declare(strict_types=1);

namespace OCA\AppTemplate\Controller;

/**
 * A controller of an app this app ships as data (a scaffold it copies into a
 * generated app). Its route lives in lib/Resources/template/appinfo/routes.php.
 */
class ScaffoldController extends Controller
{
    #[NoAdminRequired]
    public function page(): TemplateResponse
    {
        return new TemplateResponse('apptemplate', 'index');
    }
}
