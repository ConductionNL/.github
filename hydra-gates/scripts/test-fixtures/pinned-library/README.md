# pinned-library

The manifest schema version that the `@conduction/nextcloud-vue` release the apps pin ships.
`lib/test_vendored_schema_freshness.js` fails while `schemas/app-manifest-v2.schema.json` is older,
so a stale vendored copy turns this repo's helper suites red instead of only the apps' gate 22 and 53.

When the apps move to a newer library, raise `schemaVersion` (and `packageVersion`) in
`schema-version.json` in the same pull request that re-vendors the schema.
