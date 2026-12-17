# ADR-067: External HTTP Egress Is a Shared Plane (OpenConnector + One Egress Guard)

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

OpenConnector is the fleet's connector app (`CallService`, sources,
authentication, SOAP/StUF, seeded source definitions) and ADR-022 already
carries the shared-PDOK precedent ("no direct `api.pdok.nl` calls outside
openconnector"). The sweep found that outside PDOK, nothing routes through it:

- **Dutch-government connectors duplicated with divergent implementations**:
  - KVK ×2 — `procest/lib/Service/External/Kvk/KvkApiAdapter.php` vs
    `pipelinq/lib/Service/KvkApiClient.php` (+ shillinq's `Kvk` log-stub).
  - BRP/HaalCentraal ×2 — procest `HaalCentraalBrpAdapter` vs pipelinq
    `HaalCentraalClient` + `BrpCacheService` + 3 Brp* jobs.
  - Berichtenbox ×2 — **same class name `BerichtenboxService`**, different
    implementations (procest adapter dir vs pipelinq `LogiusConnector`).
  - ZGW ×3 — procest's full ZgwService facade (Zrc/Drc/Ztc/Brc/Nrc +
    `ZgwJwtValidator`), pipelinq `Zgw/ZgwApiClient`, zaakafhandelapp's
    generic `CallService` against configured sources.
- **~40 direct `IClientService` consumers across the fleet** (openbuild
  GitHub trio, decidesk ORI, launchpad 7 widget fetchers, scholiq LTI/wallet,
  portaliq OIDC, hermiq web-research, OR's own GitHub/GitLab handlers and
  `RestApiSourceFetcher`…) with **exactly two SSRF/egress guards, mutually
  incompatible**: hermiq `WebResearchEgressGuard` and launchpad
  `UrlSafetyValidator`. Everything else is unguarded.
- **Three integration styles**: raw IClientService; shillinq's
  port/adapter families (`<X>AdapterInterface` + typed `<X>Result` +
  `Log<X>Adapter`) — of which **~14 families ship only the log-stub**, an
  institutionalised green-but-dead surface; and shillinq's
  Pipelinq adapter with the fleet's only `CircuitBreaker` + `RetryPolicy` +
  persistent retry queue.
- **Raw curl transport** in pipelinq (`Payment/CurlHttpTransport.php`),
  bypassing IClientService entirely.
- pipelinq additionally runs an in-app ETL engine (S3/GCS/BigQuery/Snowflake/
  SFTP/AzureDataLake export adapters + scheduler jobs) — an OpenConnector
  inside an app.

## Decision

1. **Shared third-party APIs get exactly one adapter, in openconnector.**
   Any external API consumed by ≥2 apps — starting with KVK, BRP/HaalCentraal,
   Berichtenbox/Logius, and the ZGW family — is an openconnector source/adapter
   (ADR-019 mechanics, PDOK precedent). Apps consume it through the
   openconnector contract; app-local clients for these APIs are defects.
2. **App-specific APIs may stay app-local but follow one adapter shape**:
   interface + typed result DTO + a real transport via `IClientService`.
   Raw curl is banned. A `Log*Adapter` stub is permitted only while the
   integration is explicitly declared unimplemented (manifest
   `optionalIntegrations` / roadmap entry) — a log-stub behind a green
   feature flag is the orphaned-capability pattern (gate-52 family).
3. **One egress guard for the fleet.** OpenRegister AppHost ships a shared
   `EgressGuard` (SSRF protection: scheme/host allow-deny, private-range and
   metadata-endpoint blocking, redirect re-validation), seeded by merging
   hermiq's `WebResearchEgressGuard` and launchpad's `UrlSafetyValidator`.
   Every direct `IClientService` call to a caller-influenced URL goes through
   it. openconnector's `CallService` adopts it for configured sources.
4. **Resilience primitives are shared**: circuit breaker + retry policy +
   retry queue graduate from shillinq into openconnector/AppHost as reusable
   classes.
5. **Bulk data export to external sinks is openconnector's job.** pipelinq's
   data-lake sink suite migrates or gets an ADR-022 exception ADR.

## Known violations at HEAD (2026-07-26)

KVK/BRP/Berichtenbox/ZGW duplicates above; pipelinq `CurlHttpTransport`;
pipelinq data-lake adapters; shillinq's 14 log-stub families (declare or
delete); ~40 unguarded IClientService consumers pending EgressGuard adoption.

## Consequences

- Dutch-gov API changes (KVK v2 sunset, HaalCentraal versioning) are fixed
  once. Egress security posture becomes auditable in one place.
- openconnector gains delivery responsibility for connector requests from
  leaf teams; its contract must be versioned.
- Sequenced via `hydra/openspec/changes/consume-shared-egress-fleet-wide/`
  (guard + adapter consolidation) building on the shared-PDOK change.

## Related
ADR-019 (integration registry), ADR-022 (consume OR abstractions — PDOK row
generalised here), ADR-041 (cross-app commands), gate-23, gate-52.
