---
name: response-cachefor-needs-the-server-container-in-a-unit-test
description: "Calling cacheFor() on a Nextcloud Response inside a controller unit test fails because it resolves a service from the server container; thematiq's new asset endpoints set a plain Cache-Control header instead so the contract test could run."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 80911cbc-f0f9-49ab-b078-6d4eee5993dc.md
  visibility: public
---

2026-10-03, thematiq #684 (`documentStyle#asset`) and #685 (`appBrand#logo`). Hydra gate 25
(contract coverage) failed because the new endpoint had no test calling it. Writing that test showed
that `$response->cacheFor(...)` needs a booted server container (it pulls a service through the
server), which a bare PHPUnit run does not have. Both controllers switched to
`$response->addHeader('Cache-Control', 'public, max-age=...')`, and the tests then asserted 404 for a
missing image or unknown kind and 200 with the bytes.

**How to apply:** in controllers that must be unit-testable without a Nextcloud runtime, avoid
`Response` helpers that reach into the server container (`cacheFor`, and check others before using
them); set the header directly. When gate 25 flags a new route, the fix is a test that calls the
controller method for the error path and the success path.

Related: [[a-green-local-suite-that-ci-reddens-five-ways]]
