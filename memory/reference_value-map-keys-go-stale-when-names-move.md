---
name: value-map-keys-go-stale-when-names-move
description: "A property-anchored value map is keyed on property NAMES — a name-translation wave on development silently invalidates every key, and the tests stay green against the old base"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-15T21:10:48.622Z
  hub: hub_blast-radius
  visibility: public
---

A value-rename map is keyed by the PROPERTY that declares the enum:

```json
{ "frequentie": { "JAARLIJKS": "ANNUALLY" } }
```

That key is a **reference to a name that can itself move.** shillinq's
`feat/english-vocabulary-shillinq-batch3` forked 2026-08-12; development then
took 29 commits including three property-NAME translation waves (#541 736 names,
#552 135, #554 25). Every Dutch property my value map was keyed on —
`frequentie`, `ernst`, `urgentie`, `huidigStap`, `deelnemerType` — had **zero
declarations** on current development.

**PHPUnit was green the whole time.** It ran against the three-day-old tree,
where those keys still resolved. The staleness only surfaced at merge:
`--admin` cannot override a CONFLICT, and the merge produced **445 conflicted
files** (development had also reformatted and migrated to eslint 10).

## What to do

Resolving 445 conflicts by hand is the wrong move when the change is
**reproducible from tooling**. Branch fresh off current development and replay:
re-key the map against the NEW declarers, re-apply, re-run. `repair-value-map.js`
does the re-keying; it re-pointed 32 ghosts, this time onto the English names
(`frequentie -> frequency`), the exact inverse of the previous run.

## The check that would have caught it early

Before applying a value map, assert every key names a property some schema
actually declares. A key that declares nothing can only ever match a local
variable — see [[value-map-keys-go-stale-when-names-move]] for that failure mode, which is the same
defect arriving by a different route.

🔑 **Re-measure the map against the CURRENT base, not the base you drafted it
on.** And fetch development before trusting a green suite on a branch older than
a day or two.

Related: [[feature-branches-from-dev]], [[quality-tooling]].
