<?php

/**
 * Fixture Application whose register() and boot() hold wiring only.
 *
 * @copyright 2026 Conduction B.V. <info@conduction.nl>
 * @license   EUPL-1.2
 */

declare(strict_types=1);

namespace OCA\Fixture\AppInfo;

use OCA\Fixture\Listener\ThingCreatedListener;
use OCA\Fixture\Service\ThingService;
use OCP\AppFramework\App;
use OCP\AppFramework\Bootstrap\IBootContext;
use OCP\AppFramework\Bootstrap\IBootstrap;
use OCP\AppFramework\Bootstrap\IRegistrationContext;
use OCP\EventDispatcher\IEventDispatcher;
use OCP\IAppConfig;
use Psr\Container\ContainerInterface;

class Application extends App implements IBootstrap
{
    public const APP_ID = 'fixture';

    public function __construct()
    {
        parent::__construct(self::APP_ID);
    }

    public function register(IRegistrationContext $context): void
    {
        $context->registerService(
            ThingService::class,
            static function (ContainerInterface $c): ThingService {
                return new ThingService($c->get(IAppConfig::class));
            }
        );
        $context->registerEventListener('OCA\Fixture\Event\ThingCreatedEvent', ThingCreatedListener::class);
    }

    public function boot(IBootContext $context): void
    {
        $context->injectFn(static function (IEventDispatcher $dispatcher): void {
            $dispatcher->dispatchTyped(new \OCA\Fixture\Event\WiringEvent());
        });
    }
}
