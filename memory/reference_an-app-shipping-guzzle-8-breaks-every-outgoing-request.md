---
name: an-app-shipping-guzzle-8-breaks-every-outgoing-request
description: "An app whose vendor/ ships its own guzzlehttp/guzzle (stackiq had ^8.2) shadows Nextcloud's Guzzle 7; NC 34 sets CURLOPT_HTTP_VERSION and Guzzle 8 throws, so EVERY outgoing HTTP request on the server fails (PDOK proxy, webhooks, appstore)"
metadata:
  node_type: memory
  type: reference
  hub: hub_platform
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-26T16:48:46.437Z
  visibility: public
---

Found 26 Oct on :8080. integriq's PDOK proxy returned `{"docs":[],"numFound":0,"stale":true}` and its log showed `http_status 503, circuit_state open`, while `curl` from the container reached api.pdok.nl fine.

Reproducing with Nextcloud's own `IClientService->newClient()->get()` gave `GuzzleHttp\Exception\InvalidArgumentException: Passing CURLOPT_HTTP_VERSION (84) in the "curl" request option is not supported`. The loaded `GuzzleHttp\Client` came from `custom_apps/stackiq/vendor/guzzlehttp/guzzle` 8.2.0, because stackiq's composer.json required `^8.2`. Whichever app's autoloader loads Guzzle first wins for the whole process.

**Symptoms that look unrelated:** connectors' circuit breakers open (the connector turns the exception into a 503), `occ app:install X` says "not found on the appstore", and webhooks fail silently.

**How to apply:**
- When outgoing calls fail but curl from the container works, reproduce with IClientService and check which file `GuzzleHttp\Client` loads from (ReflectionClass::getFileName).
- Apps must use `IClientService`, or a php-scoped Guzzle, never a global vendor Guzzle.
- Stopgap: `occ app:disable <app>` and let the breaker window pass.

Related: [[a-mock-source-never-reaches-guzzle-so-an-array-body-hides]].
