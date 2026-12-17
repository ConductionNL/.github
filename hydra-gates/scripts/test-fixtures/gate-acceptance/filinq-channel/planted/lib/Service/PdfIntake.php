<?php
class PdfIntake {
    // Writing "%PDF-1.4" by hand is what the gate catches; this comment is not.
    public function isPdf(string $bytes): bool {
        return str_starts_with($bytes, '%PDF-') === true;
    }

    public function filinqPage($urlGenerator): string {
        return $urlGenerator->linkToRoute('filinq.page.index');
    }

    public function boot(): void {
        include_once __DIR__ . '/../../vendor/autoload.php';
    }

    public function roots(): array {
        return ['filinq' => ['OCA\Filinq', 'OCA\DocuDesk']];
    }
}
