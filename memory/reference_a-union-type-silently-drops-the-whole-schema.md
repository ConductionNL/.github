---
name: a-union-type-silently-drops-the-whole-schema
description: "A JSON-Schema union type (\"type\": [\"string\",\"null\"]) makes OpenRegister's importer drop the ENTIRE schema, with no error and nothing at warn level."
metadata:
  node_type: memory
  type: reference
  originSessionId: c87985f6-fc3c-4c6e-a61f-2104225cda68
  modified: 2026-08-30T21:18:07.700Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **`"type": ["string", "null"]` ON ONE PROPERTY DROPS THE WHOLE SCHEMA FROM THE IMPORT.** Not the property — the schema. OpenRegister's `ImportHandler` skips it silently: the reimport endpoint still returns `{"success":true}`, the stored schema keeps its old version, and nothing appears in `nextcloud.log` at loglevel 2 (the relevant lines are debug/info).

Measured 2026-08-30 on pipelinq: adding `propertyMappings` to the `pipeline` schema looked like it did nothing. `occ upgrade` ran the repair step, `POST /apps/pipelinq/api/settings/reimport` returned success, and schema 48 stayed at 3.1.0 through both. The union type on the nested `totalsProperty` was the whole cause; replacing it with `"type": "string"` made the same import land immediately.

🔑 **The instrument that settled it: count schemas in vs out.** Everything else lies.

```php
$data = $loader->ensureSourceType(data: $loader->loadConfigurationFile());
echo count($data['components']['schemas']);          // 101
$res = $cfg->importFromApp('pipelinq', $data, '9.9.9', force: true);
echo count($res['schemas']);                          // 100  ← one dropped
// then print the returned slugs and diff against the file's keys
```

101 in, 100 out, and the missing one names itself. Do NOT debug this by reading the loader (it produced the right data), the log (silent), or the endpoint's response (success).

An absent value needs no union: **omit the key instead.** See [[four-layers-agreed-on-a-shape-none-of-them-produced]] and [[a-schema-with-no-writer]] for the neighbouring shapes of this failure.

⚠️ Related, same session: `propertyMappings` had never been declared on the `pipeline` schema at all, so magic-table storage dropped every mapping the pipeline editor wrote. The register's own `x-changelog` already names the rule — *"declared explicitly because magic-table storage drops undeclared properties"*. **An undeclared property is discarded on write; a union-typed property discards its whole schema on import.** Both are silent.


## Second instance, 2026-08-31: pipelinq's `pipeline` schema

Same failure, found from the other end. pipelinq's E2E **and** Newman both died seeding
demo data with HTTP 412 — never reaching a single spec:

```
Pipelinq register or schemas are not provisioned — run the provisioning step first.
```

That is `DemoSeedService::resolveContext()` returning null. The reimport in the SAME log
returned `success: true` and listed every schema id except one:

```
"register":"16", "client_schema":"19", ... "pipeline_schema":""
```

🔑 **The empty id is the tell, and it is visible in the reimport response.** Cause:
`"totalsProperty": { "type": ["string","null"] }` in `lib/Settings/pipelinq_register.json`,
added by the pipeline-scope feature. One union in the file, one empty schema id, same
schema. `totalsProperty` was not required, so the `null` was redundant — optionality is
absence, not a nullable union. Fixed in pipelinq#1603.

⚠️ **Do not scan for this with "any `type` that is a list".** Doing so across the fleet hit
stackiq's `stackiq_mock_register.json` at `/components/objects[45..47]`, where
`type: ['Functional management']` is a mock object's *data*, not a schema declaration. Only
property definitions under `components/schemas/**/properties` count. The defect was a single
instance, not a class.

## Two other instruments that lied while chasing it

- I claimed `tests/e2e/ci-seed.sh` discarded the response body on failure. **It prints it**
  (`head -c 1200 "$body"`) and always did. The exact message was in the CI log the whole
  time; reading it would have replaced an hour of reading PHP. I had blamed the Contacts
  integration on that false premise → [[an-error-handler-that-throws-hides-the-error-it-was-formatting]].
- A `Release` run reporting **success** proves nothing about the App Store: on an *unstable*
  release the `Register and upload to Nextcloud App Store` step is **skipped**. Check the
  STEP, not the run → [[seven-fleet-apps-cannot-publish-a-release]].
