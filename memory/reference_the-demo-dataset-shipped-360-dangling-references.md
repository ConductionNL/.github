---
name: the-demo-dataset-shipped-360-dangling-references
description: "dossiq's demo set had ALL 360 uuid references as the 00000000-0000-4000-8000 placeholder; nothing noticed because the demo import itself never landed until 2026-09-04"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T18:53:12.210Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**`dossiq_mock_register.json` shipped 444 demo objects in which every one of the
360 uuid references was the placeholder `00000000-0000-4000-8000-0000000000NN`.
Not one resolved.** Every demo case pointed `caseType`, `status`, `result` and
`parentCase` at nothing, so the dashboard fired a 404 per reference and a demo
case rendered with no type and no status.

🔑 **A defect under a defect.** Nothing noticed for the file's whole life because
the demo import ITSELF never landed (fixed by dossiq#1806 + #1808 on 2026-09-04).
No code had ever read the data, so nothing had ever noticed it points nowhere.
**Fixing a broken importer is the moment to re-check what it imports.**

**The measurement, which is two lines and worth running on any seed file:**

```python
have = {o['@self'].get('id') or o['@self'].get('slug') for o in objs}
# then walk every uuid-shaped string value and check membership
```

360 of 360 dangling was not a sampling problem, it was every single one.

**The repair, and why it is not a guess:**

1. Objects carried only `@self.slug`; OpenRegister assigns uuids at import. So
   give each a DETERMINISTIC `@self.id` from its slug.
   `ObjectService::extractUuidAndNormalizeObject()` reads `@self.id` (then `id`)
   and uses it as the target uuid, so the imported object really carries it, and
   a re-import updates rather than duplicating.
2. Rewrite each placeholder to an object of the schema **the property's own
   `$ref` names**. Read the target from the schema; never infer it from the
   property name where a `$ref` exists.

⚠️ Eight properties declared NO `$ref`. Six were optional: **drop the value
rather than invent one** (absent is honest, a uuid pointing nowhere is not). Two
were REQUIRED (`inspectionChecklistRun.case` / `.template`) so those were
resolved from the property name, which is inference and was labelled as such.

**Verified by counting 4xx on the dashboard, not by reading the page:** 10 before
(9 reference lookups), 1 after (a `hermiq` probe, app not installed). A quick
`page.on('response', r => r.status() >= 400)` probe is the fastest instrument
here and it names the URLs, which the console message does not.

The generator that produced the file is NOT in the repo, so it will emit
placeholders again. This repaired the shipped output only.

Related: [[proposals-are-cases]], [[hub_ci-lies]],
[[read-the-exit-code-not-the-summary-line]].
