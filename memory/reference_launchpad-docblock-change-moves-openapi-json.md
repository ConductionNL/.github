---
name: launchpad-docblock-change-moves-openapi-json
description: "In launchpad, editing the docblock summary of a routed controller method changes openapi.json, so check:strict goes red on OpenApiDriftTest and lint:openapi until `composer openapi:generate` is run and openapi.json committed."
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---

launchpad generates `openapi.json` from controller docblocks. Changing the first line of a routed method's docblock (20 Nov 2026: `TemplateController::gallery`, PR #1447) makes `composer check:strict` fail twice: `lint:openapi` ("openapi.json is not what `composer openapi:generate` writes") and PHPUnit `OpenApiDriftTest::testTheCommittedDocumentIsCurrent`. The diff check does not catch it.

**How to apply:** after touching a routed controller's docblock, run `composer openapi:generate` and commit `openapi.json` before the one suite run.

Related: [[quality-tooling]]
