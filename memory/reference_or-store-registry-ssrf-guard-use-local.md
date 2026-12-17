---
name: or-store-registry-ssrf-guard-use-local
description: "OpenRegister's store refuses localhost/private registry URLs (SSRF guard), so a demo box cannot be its own registry over HTTP; use registry_url \"local\""
metadata:
  node_type: memory
  type: reference
  hub: or-gotchas
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-28T04:30:22.794Z
  visibility: public
---

OpenRegister's store fetches its registry over HTTP behind an SSRF guard that refuses localhost and private addresses. On :8080 (`http://localhost:8080`) the instance can therefore never be its own registry, and the store page just says the registry did not answer.

Since openregister `feat/store-local-registry` (DQ-L6, 28 Oct 2026), `registry_url` = `local` makes the store read its schema in-process from this instance's own register (LocalStoreRegistry), with RBAC still applied. Use that for demo and example-set installs; pipelinq's Zuiddrecht set fragment `73-store.json` does.

Related: [[or-gotchas]]
