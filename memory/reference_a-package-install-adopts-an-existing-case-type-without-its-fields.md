---
name: a-package-install-adopts-an-existing-case-type-without-its-fields
description: "In dossiq, installing a package whose case type already exists only adopts it, so the package's own case-type fields never reach instances that had it; since decision 273 adoption fills missing fields only"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

31 Oct 2026, lane dq-build-1: a planned `klachtbehandeling` package would have shipped `sessions[]` and `recordImports` that never landed, because `klacht-behandeling` ships in the register on every instance (adopt-by-id, decision 190). The lane completed the case type in the register instead (dossiq #4872) and suspected other packages lost data the same way (e.g. wmo-melding record imports).

Ruben, decision 273: adopting fills only the case-type fields the stored type lacks and never overwrites (dossiq #4884, merged 1 Nov 2026).

**How to apply:** data that must reach every instance belongs in the register's case type or relies on fill-missing adoption; do not assume a package install writes it.

Related: [[example-set-install-skips-what-its-record-already-holds]]
