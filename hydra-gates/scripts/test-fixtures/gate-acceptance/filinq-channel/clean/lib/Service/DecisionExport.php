<?php
use OCA\Filinq\Event\DocumentGenerationRequestedEvent;

class DecisionExport {
    public function render($dispatcher, string $body): ?string {
        if (class_exists(DocumentGenerationRequestedEvent::class) === false) {
            throw new \RuntimeException('filinq is not installed');
        }
        $event = new DocumentGenerationRequestedEvent('dossiq', $body);
        $dispatcher->dispatchTyped($event);
        return $event->getResultId();
    }
}
