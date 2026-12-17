---
name: a-lost-fetch-race-permanently-hides-a-widget
description: CnDetailPage materialises its body ONCE, gated on the object arriving — so when fetchObject beat fetchSchema, the Data widget was filtered out forever and every scalar field vanished, intermittently.
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

# A LOST RACE THAT NEVER RECOVERS LOOKS LIKE A MISSING FIELD

shillinq#1073: a detail page rendered its title and a **Related** panel with
**every declared scalar field missing** — intermittently, on identical code.
Fixed in nextcloud-vue#726 (`bdf70782`).

## The mechanism

```js
tasks.push(store.fetchObject(type, this.objectId))   // parallel
tasks.push(store.fetchSchema(type))
```

- `shouldRenderAutoBody` gates on `currentObject` and **NOT** `currentSchema`
- when the object wins, `materializeAutoBody()` filters the Data widget out
  because `!currentSchema` is momentarily true
- the body materialises **ONCE** (`if (active && !this.autoBodyLayout)`) and
  resets only on `resolvedObjectType` change

So a race lost by milliseconds became permanent for the life of the page.
`CnObjectDataWidget` carries `v-if="… && currentSchema"`; `CnRelatedObjectsWidget`
does not — which is exactly why Related survived and the fields did not.

🔑 **When one of two sibling widgets renders and the other never does, diff
their GUARDS before diffing the data.** The asymmetry in the template was the
whole answer, and it was visible before any of the four hypotheses I chased.

## How it defeated four explanations

| hypothesis | why it looked right | why it was wrong |
|---|---|---|
| stale/wrong row clicked | `.first()` on a shared type | id-addressed navigation failed too |
| schema has no properties | plausible for a new schema | the page's own fetch returned 8 |
| the object lacks data | would explain everything | payload carried the value, HTTP 200 |
| manifest config wrong | new page vs old page | byte-identical config shape to a working page |

⚠️ **I called it "confirmed real" off ONE failing run, then "intermittent"
off ONE passing run.** Both were single observations. For a race, *one run
proves nothing in either direction* — the honest statement is a rate, or a
mechanism read from the code. The mechanism is what settled it.

## The fix shape worth reusing

Record that the omission was PROVISIONAL and redo it once the missing input
arrives — guarded by a flag, not by "is the thing absent?":

```js
this.dataWidgetDeferred = !this.currentSchema     // set where you filter
…
currentSchema(schema) {                            // redo exactly once
    if (schema && this.dataWidgetDeferred) this.materializeAutoBody()
}
```

A flag, because "re-add it whenever it is missing" would rewrite a body the
user had deliberately edited.

Related: [[verify-the-premise-before-hunting-the-cause]] ·
[[a-check-that-did-not-run-looks-exactly-like-one-that-passed]]
