---
name: parallel-nc-vue-heads-that-change-the-schema-each-take-the-next-version
description: "nc-vue heads that change the manifest schema each bump to the same next version with their own hash; the batch integrator must fold them into one version, re-record the sha256 over the merged schema and check the spec merge dropped no tests."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Batch 24t2u to 24t2x (29 to 30 Oct 2026): three heads each took 2.164.0, two took 2.165.0, two 2.166.0 and 2.167.0 on their own, each with a hash covering only its own change. The integrator (INT-NCV) re-recorded ONE version per batch with a new sha256 over the merged schema, and listed every change in the version test's comment. Merging the schema spec files once put one lane's tests inside another's block without its `linksPage` helper (2 failures, 4 eslint errors).
**How to apply:** lanes may bump, but say "integrator renumbers" in the queue line; the integrator re-records the hash over the merged schema and diffs the spec files after the merge. A dossiq or pipelinq consumer must wait for the release that carries its key.

Related: [[reserved-schema-numbers-go-stale-with-parallel-lanes]]
