---
name: bare-schema-key-refs-survive-a-slug-rename
description: "OpenRegister relations refer to their target by BARE schema key as well as by #/components/schemas path — a rename tool that only rewrites the path form leaves dangling refs that nothing reports"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-15T19:32:24.550Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

An OpenRegister relation property carries `type: string` + `format: uuid` +
`$ref`. The `$ref` may be **either** form:

```json
"catalog": { "type": "string", "format": "uuid", "$ref": "catalogus" }
"catalog": { "type": "string", "format": "uuid", "$ref": "#/components/schemas/catalogus" }
```

`rename-slugs.js` rewrote the PATH form, the `"schemas": [...]` arrays and the
schema MAP KEYS — and missed the bare form entirely. Renaming `catalogus` →
`catalog` and `voorstel` → `proposal` left **five** refs pointing at keys that
no longer existed.

**Nothing notices.** A dangling `$ref` is valid JSON, passes `php -l`, passes
phpstan/psalm/phpcs, and breaks no test — the relation just stops resolving at
render time and the picker comes up empty. Only **gate-54 relation-dialect**
sees it, and only if you read its log (see
[[gate-helper-writes-a-log-not-an-exit-code]]).

**The check that catches it** — union the schema keys across EVERY register file
(`lib/Settings/*register*.json` + `lib/Settings/register.d/*.json`), then flag
any non-`#`-prefixed `$ref` whose value is not in that union. Scoping the union
to one file produces false positives: procest's `informatieobjecttype` resolves
in a sibling register.

Report the file count and the key count with the result — a zero-file glob
prints "0 dangling" and reads as a pass.

Related: [[rename-crossing-boundaries]],
[[a-property-name-is-rarely-only-that]], [[or-gotchas]].
