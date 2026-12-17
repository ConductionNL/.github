---
name: a-gate-can-decide-nothing
description: A guard split across two conditions decides nothing — mutating the allow-list PASSED the test; keep the decision and the action in ONE structure
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T08:32:43.894Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

**A security gate can be present, read as real in review, and decide nothing.**

Portaliq's public-widget gate (2026-08-15) held an allow-list *and*, separately,
a hard-coded render condition:

```js
const PUBLIC_WIDGET_KEYS = new Set(['markdown'])
// template:
v-if="isPublic(widget.widgetKey) && widget.widgetKey === 'markdown'"
```

The second condition made the first inert. Adding `files` to the allow-list
changed **no behaviour** — so the mutation test that added it **PASSED**, and
the e2e test could not tell. `isPublic()` was decorative.

🔑 **The fix is STRUCTURAL, not a stronger test.** Collapse the decision and
the action into one structure so a mutation of it is observable:

```js
const PUBLIC_WIDGETS = { markdown: MarkdownBlock }   // the map IS the gate
componentFor(key) { return Object.hasOwn(PUBLIC_WIDGETS, key) ? PUBLIC_WIDGETS[key] : null }
```

Same mutation now fails. **A flag consulted BESIDE an independent condition is
this defect with a different spelling** — watch for `isAllowed(x) && <other
check>`, `if (permitted) { if (type === …) }`, and any allow-list whose entries
are not themselves what gets used.

🔑 **This is why a first-run-green suite deserves mutation testing.** 15/16
passed on the first run here; the one mutation that should have failed is what
surfaced it. Five mutations were run in total (sanitiser bypass, `published`
filter dropped, invalidation disabled, cache-key `audience` removed) — the
other four failed correctly, which is what made the odd one out legible.

Related: [[dead-gates]], [[always-fix-preexisting]].
