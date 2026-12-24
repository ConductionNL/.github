<?php
class DecisionExport {
    public function render($container, string $body): string {
        $pdf = $container->get(\OCA\Filinq\Service\PdfService::class);
        if ($pdf !== null) {
            return $pdf->fromHtml($body);
        }
        return "%PDF-1.4\n" . $body . "\n%%EOF\n";
    }
}
