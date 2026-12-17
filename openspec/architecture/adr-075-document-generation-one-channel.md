# ADR-075: Document/PDF Generation Has One Owner and One Channel

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

DocuDesk is the fleet's document app (Mpdf/PhpWord backends, PDF/A-3,
templates). The sweep found **five different ways apps currently reach a
PDF**, none via a published contract:

1. Duck-typed container-get of `OCA\DocuDesk\Service\PdfService`
   (`decidesk/lib/Service/MinutesDocumentService.php:301-303`,
   `BoardEvaluationReportService.php:208`).
2. Duck-typed `OCA\DocuDesk\Service\DocumentService::generateDocument()`
   (`hrmq/lib/Service/HrDocumentService.php`).
3. **Loopback HTTP POST** to `/apps/docudesk/api/correspondence/generate`
   via IClientService (`openbuild/lib/Service/DocumentGenerationService.php`).
4. **A phantom endpoint**: scholiq's `ReportCardPdfDelegationService` POSTs to
   `/apps/docudesk/api/v1/documents/render`, which its own docblock admits
   does not exist (fail-soft, records `docudeskRenderError`) — green-but-dead.
5. Self-embedding: procest links dompdf directly in ~10 services; decidesk
   hand-assembles raw `%PDF-1.4` bytes
   (`decidesk/lib/Service/RegulatorExportService.php:638`); shillinq's
   `AbstractDocumentReportGenerator` resolves `\Dompdf\Dompdf` **from
   OpenRegister's vendor directory** (cross-app vendor reach — same failure
   class as the sabre/xml shadowing incident); OpenRegister itself grew a
   parallel `Reporting/` Dompdf stack.

larpingapp's `DocuDeskPdfRenderer` (availability check + delegation +
declared fallback) is the closest thing to the right pattern.

## Decision

1. **DocuDesk owns document/PDF generation for the fleet.** The
   `pdf-export` capability row in ADR-022's table is the governing
   abstraction; DocuDesk publishes a versioned PHP contract
   (interface package or AppHost-registered capability per
   `optional-integration-pattern`) with: render-HTML-to-PDF,
   render-template-with-data, and PDF/A conversion.
2. **One channel.** Apps consume the capability through the published
   contract resolved via the capability registry — never by duck-typed
   container-gets of DocuDesk internals, never by loopback HTTP to DocuDesk
   routes, never by guessing endpoints.
3. **Banned outright**: hand-rolled PDF byte emission; embedding a PDF engine
   in a leaf app for OR-backed documents; loading another app's vendor
   directory. Apps with a genuine standalone need (DocuDesk itself; OR's
   scheduled reporting — pending consolidation review) document it per
   ADR-022's exception clause.
4. **Absence is explicit.** When DocuDesk is not installed, the capability
   resolver returns absent and the app degrades visibly
   (`CnIntegrationGate`), never silently logging success.

## Known violations at HEAD (2026-07-26)

decidesk (duck-type + raw %PDF), hrmq (duck-type), openbuild (loopback HTTP),
scholiq (phantom endpoint), procest (embedded dompdf ×10 services), shillinq
(OR vendor-dir reach), openregister `Reporting/` (consolidation review:
either DocuDesk consumes it or it consumes DocuDesk).

## Consequences

- One rendering engine to secure (PDF parsing/rendering is a classic attack
  surface) and one place to implement PDF/A + digital-signing correctly.
- DocuDesk's contract becomes public API with deprecation discipline.
- A future gate extends gate-27 (no-phantom-cross-app-rpc) with the DocuDesk
  channel denylist: `\OCA\DocuDesk\` references outside the contract,
  loopback HTTP to `/apps/docudesk/`, `%PDF-` string assembly, cross-app
  vendor autoload reach.

## Related
ADR-022 (capability table), ADR-041 (cross-app command channels), gate-27,
`optional-integration-pattern` change, larpingapp `DocuDeskPdfRenderer`
(reference consumer).
