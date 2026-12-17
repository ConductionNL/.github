---
name: a-page-template-drops-a-param-it-does-not-declare
description: "A pageInstance param that the pageTemplate does not declare in BOTH its page body and its params list is discarded during expansion, with no error anywhere."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-06T08:44:13.595Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

A `pageInstances` entry passes `params` to a `pageTemplates` entry. Adding a key to
the instance is **not enough**: `expandPageTemplates()` fills only the placeholders
the template declares, and the template declares them in **two** places.

```jsonc
// src/manifest.d/00-templates.json — indexScaffold
{
  "id": "indexScaffold",
  "page":   { "config": { "columns": "{{columns}}", "extend": "{{extend}}" } },  // 1. the placeholder
  "params": [ { "name": "columns", "required": true },
              { "name": "extend",  "required": false } ]                        // 2. the declaration
}
```

🔑 **Either one alone is inert, and neither omission errors.** Measured on humaniq
2026-09-06 while wiring `config.extend`:

- instance param only → effective manifest carried `extend` on **0 of 113 pages**;
- placeholder added, `params` entry still missing → still **0 of 113**;
- both → exactly the one page that asked.

The instance plainly read `"extend": ["calculations"]` the whole time.
`check:manifest` PASSED throughout (the v2 page `config` is
`additionalProperties: true`), and `check:manifest-parity` PASSED too — because the
key never reached the effective manifest, so the baseline never had to change. **A
green parity check after a manifest edit is the tell**: if the baseline needed no
update, the edit did nothing.

🔑 **Verify the EFFECTIVE manifest, never the fragment:**

```bash
node tests/verify-manifest-parity.js --update
python3 -c "import json;m=json.load(open('tests/fixtures/manifest-baseline/manifest-canonical.json'));\
print(sum(1 for p in m['pages'] if (p.get('config') or {}).get('<key>')))"
```

This is the third layer of the same `remainingHours` bug: OpenRegister needs
`_extend=calculations` to evaluate a `materialise: false` calculation, CnIndexPage
could not send it ([[menu-query-presets-do-not-resolve-at-tokens]] sibling, nextcloud-vue#1007), and the
template then dropped it. Each fix looked complete and changed nothing visible.

Related: [[a-cross-app-leafs-js-half-was-never-loaded]], [[present-is-not-wired]], [[a-gate-finding-is-a-question-not-an-instruction]].
