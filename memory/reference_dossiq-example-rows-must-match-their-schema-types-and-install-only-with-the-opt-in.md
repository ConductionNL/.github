---
name: dossiq-example-rows-must-match-their-schema-types-and-install-only-with-the-opt-in
description: "Example and seed rows are validated against the register schema, so uuid-format references need the @ref:<schema>:<slug> token, JSON-string properties must be encoded strings, and package examples install only when demo_data_decided is installed."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Learned 17-18 Oct 2026 on dossiq (:8080).
- 44 example objects were refused on every import because slugs sat in properties declared `format: uuid`. Fix: OpenRegister's seed-reference token `@ref:<schema>:<slug>`, resolved by ImportHandler to the sibling uuid before validation. A bare slug, a missing example or a wrong-schema target fails `tests/Unit/Settings/ExampleReferencesResolveTest.php`. Code that reads such a field raw (e.g. a test grouping on `caseType`) must read the token as the slug.
- Properties the register declares as strings but the app thinks of as arrays (statusHistory, geometry, activity, missingFields, relatedCases, skippedPhases) must be JSON-encoded strings. A package example with a readable array made OpenRegister refuse the row and roll back the whole package install. `PackageExamples` now re-encodes via `JsonEncodedStringProperties`; `PackageExampleRowsMatchTheirSchemasTest` validates every shipped example file against the effective register.
- A package's `examples/` rows install only when dossiq app config `demo_data_decided` = `installed` (the key the setup wizard writes; "Geen" writes `skipped`). Set it BEFORE `occ dossiq:package:install <ids>`. A newer package version adds its new example rows only on re-install.
- If example data is turned on after a package is already installed, that package's examples do not install. Run occ as www-data (`docker exec -u www-data nextcloud php occ dossiq:package:install ...`); as the wrong user it prints nothing.
- A reinstall reports existing rows "already present" and does not update them, so new case-type keys (sideCards, overviewCards) never reached existing case types (19 Oct); after a forced register import (`POST /apps/dossiq/api/settings/load`) only the new keys were PATCHed.
**Why:** each of these failed silently or rolled back a whole install, and :8080 had the key unset.
**How to apply:** when adding example rows, validate them against the schema, use `@ref:` for uuid references, and on :8080 opt in first, then install.

Related: [[scholiq-env-and-or-gotchas]] [[a-seed-that-writes-one-key-of-two-reopens-the-wizard]] [[8080-is-an-example-environment]] [[openregister-imports-register-objects-on-every-import]]
