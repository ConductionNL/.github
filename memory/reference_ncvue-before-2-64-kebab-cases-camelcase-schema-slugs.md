---
name: ncvue-before-2-64-kebab-cases-camelcase-schema-slugs
description: "nextcloud-vue 2.60 to 2.63 rewrote a camelCase schema name in an object source (statusType) to kebab-case (status-type), so OpenRegister answered 404 and the widget showed 'Could not load'; fixed in 2.64.0, capitalised names (learniq) got a fallback later"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

Found 2026-10-06 on the dossiq case page: the stages widget said "Could not load the stages". It asked `/objects/dossiq/status-type`; dossiq's schema slug is `statusType` (that URL answers 200). Cause: the library's `schemaRefSlug.js` / `resolveObjectOpType` kebab-cases the schema name. The code is identical in 2.60.0, 2.61.0 and 2.62.0, so it was not new in 2.62.

Blast radius measured then: about 20 dossiq schemas, 78 of pipelinq's manifest schema references (113 of its 131 slugs are camelCase; `crmTask` 200 vs `crm-task` 404), and three capitalised learniq names (`LearniqSettings`, `SubjectTeacherAssignment`, `dataSubjectRequest`).

Fixed in nextcloud-vue#1337, released as **2.64.0** (camelCase passes through as written); a fallback that retries capitalised names as written came in #1340 (2.65.0). A lowercase workaround (`statustype`) in an app's manifest should be removed once it is on 2.64+.

**How to apply:** an object-source widget that is empty or 404s on an app pinned below 2.64: check the request URL in the network tab against the register's real slug before suspecting the app.

Related: [[a-new-manifest-page-type-must-land-in-three-places]]

Origin (c16bbb9a): the kebab-casing came from nextcloud-vue #1263 (`fix/slugify-ref-relation-resolver`, 2026-09-26), fixing learniq's multi-word PascalCase `$ref` 404. That lane changed `CnStagesWidget.spec.js` (dossiq `stagesSource: { schema: 'statusType' }`) to expect `status-type`, and the CI-fix lane changed the Playwright stub in `e2e/stages-widget.e2e.js` to `**/api/objects/dossiq/status-type/st-work`; the old test was right (dossiq's real slug is `statusType`). Rule: when a resolver or slug fix makes an existing test or stub fail, curl both slug forms on a live register before "fixing" the test.
