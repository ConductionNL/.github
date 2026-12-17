---
name: or-flow-node-config-contracts
description: "Four OpenRegister flow-node config contracts that fail SILENTLY when authored wrong — filter conditions are JsonLogic, delete must match exactly one row, source auth lives in configuration.headers, and a template inside a string returns the raw typed value"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-11T16:27:20.152Z
  hub: or-gotchas
  visibility: public
---

Authoring eight working flows against the live engine (2026-08-11) turned up
four config contracts that are **accepted at save time and then misbehave at
run time**. Each one produces a green-looking run.

## 1. `filter` conditions are JsonLogic, not templates

```json
{"condition": {"==": [{"var": "json.status"}, "synced"]}}   // right
{"condition": "{{ status == \"synced\" }}"}                  // accepted, keeps EVERYTHING
```

The string form passes the config guard and then filters nothing, so every
downstream step sees the full set. It flagged 11 objects instead of 9 and the
run was green throughout. **A filter that filters nothing is the quietest way to
break a pipeline.**

## 2. `object-write` delete must match EXACTLY ONE row

`match` is a LIST OF PAIRS, not an object:

```json
"match": [{"property": "sourceId", "value": "{{ sourceId }}"},
          {"property": "status",   "value": "flagged"}]
```

An object (`{"sourceId": "x"}`) raises *"Every match entry must name a property
and a value."* And a match resolving to more than one row is REFUSED — a
deliberate mass-delete guard — so a per-item sweep needs enough pairs to be
unique. One pair matched the source record as well as its finding; the other
matched all eleven findings; together, exactly one.

## 3. A Source's auth goes in `configuration.headers`

```json
{"configuration": {"headers": {"Authorization": "Basic …", "OCS-APIRequest": "true"}}}
```

The top-level `headers` field AND `auth`/`username`/`password` both persist
happily and are then **ignored by the call path**. The source reads as correctly
configured on every screen while every call it makes returns 401.

## 4. ~~A template inside a larger string returns the RAW TYPED VALUE~~ — WRONG, retracted 2026-08-11

**This contract does not exist. I made it up from a misread run.**

`"sourceId": "id-{{ item.id }}"` interpolates correctly and writes the STRING
`id-1`. `FlowValueTemplate` already distinguishes the two cases properly:
`WHOLE` is anchored (`/^\{\{…\}\}$/`) so a value that is ONLY a placeholder
returns the raw typed value, and anything else goes through
`preg_replace_callback` and comes out a string. That is the behaviour you want,
and it is what ships.

🔑🔥 **How the false claim was manufactured:** I changed the config, re-ran, and
read `flow-runs?flowId=…` — which returns runs OLDEST FIRST. I read the original
failing run three times in a row and concluded the fix had not worked. The real
lesson is the one already recorded in
[[flow-runs-flowid-is-a-uuid-not-the-numeric-id]]: **read THIS run,
and check the ordering of any list you take `[0]` from.**

⚠️ It reached a commit message, a summary to Ruben, and this file before being
checked. A contract asserted from a run you did not confirm is fresh is a guess.

## Also worth knowing

- `explode` path for a source-call response is **`response.body`**, not `body`.
  Wrong path → `in=1 out=0` and a `completed` run that wrote nothing.
- `map` resolves a STORED openconnector Mapping by id/uuid/slug. An inline
  object is rejected with `No mapping matches "Array"`. Inline field derivation
  is `set-fields`.
- `stopped` is a SUCCESS terminal state (the End node halts the token);
  `completed` means every token reached a terminal place without an End.

🔑 **Every one of these is why the coverage asserts what a run CHANGED, never
just its status.** A run reports `completed` when every step processed zero
items.

Related: [[builder-e2e-green-is-not-engine-green]] ·
[[flow-runs-flowid-is-a-uuid-not-the-numeric-id]] · [[or-gotchas]]
