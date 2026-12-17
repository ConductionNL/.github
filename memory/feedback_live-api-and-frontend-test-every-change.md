---
name: live-api-and-frontend-test-every-change
description: "Ruben 1 Dec 2026: unit tests + psalm are not enough; every change gets real API calls and a real frontend check on a running instance before descriptions or replies claim it works."
metadata:
  node_type: memory
  type: feedback
  hub: hub_patterns-tests-and-e2e
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-12-01T08:28:30.780Z
  visibility: public
---

Ruben (1 Dec 2026), after I reported #3135's review fixes as verified by the unit suite and psalm only: "we also need to do real api and frontend test on each change".

**Why:** a PR description or a review reply says the behaviour works; maintainers (blizzz) check such claims against a running instance. Unit tests with mocks can pass while the route, the middleware or the UI behaves differently.

**How to apply:** for every change, before writing "fixed" or updating a description: replay the scenario through the real API (each role: manager, reader, outsider; the exact reproduction a reviewer gave, also the malicious variant) and check the UI in a browser with a screenshot. For nextcloud/tables use the V instance (:8205, PostgreSQL) under `~/tables-lanes/V.lock`. Put the live evidence in the PR's "How it was tested". Hold descriptions and replies until it ran.

Related: [[nextcloud-tables-maintainer-preferences]].
