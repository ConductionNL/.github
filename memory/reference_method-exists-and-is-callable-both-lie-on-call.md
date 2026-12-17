---
name: method-exists-and-is-callable-both-lie-on-call
description: "2026-08-12 — method_exists() is false for __call() methods (incl. Entity::getId), and the standard is_callable() fix returns TRUE for every name, turning a silently-off guard into a silently-on one"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T22:29:21.361Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Measured 2026-08-12 across all 18 fleet apps against the server's own
`lib/public/AppFramework/Db/Entity.php`, **with concrete controls returning `true`**,
so the falses are the `__call` mechanism and not a broken probe.

## Both probes lie, in OPPOSITE directions

| probe | on a `__call()` class | consequence |
|---|---|---|
| `method_exists($x, 'anything')` | **false** for every magic method | guard silently **OFF** |
| `is_callable($x, 'anythingAtAll')` | **`true` for ANY name** | guard silently **ON**, call raises at runtime |

🔴🔥 **The standing advice — "`method_exists()` misses magic methods, so use
`is_callable()`" — IS WRONG AS STATED, and I propagated it.** A probe swap converts a
silently-false guard into a silently-**true** one. ✅ **The call must be made
exception-safe in the SAME edit.** Probe-swap alone is a different failure with a worse
blast radius.

⚠️ Same family as [[broken-code-is-load-bearing-for-security]] at the probe
layer: **the always-false predicate was suppressing a call that does not work.**

## ⚠️ `Entity::getId()` IS MAGIC — 23 sites fleet-wide

`method_exists($x, 'getId')` is **false on every Nextcloud entity**. Found only because
the sweep used `getId` as its **concrete control** and *the control failed*.
Corroborated by a pre-existing comment at
`pipelinq/lib/Service/PosTransactionService.php:1452`.
🔑 **A failing control is a RESULT, not a broken rig.** That is how the pattern widened
— and it voided several earlier "false positive" verdicts that had excluded `getId` by
assumption.

## Live defects found (a FLOOR, see blind spots)

| | site | effect |
|---|---|---|
| 🔴🔴 | `openregister` `MultiTenancyTrait:742` | **cross-tenant write enforcement OFF for 8 of 12 mappers**, 24 call sites |
| 🔴🔴 | `openconnector` `PeppolOutboundConsumer:115,121` | **fails OPEN** — any register can trigger a PEPPOL transmission |
| 🔴 | `softwarecatalog` `MergeOrganisatieService:450` | merge repoints nothing while tombstoning the source org |
| 🔴 | `pipelinq` ×3 listeners | POS loyalty points, expense approval, Berichtenbox all dead |
| ✅ | `openbuild` ×3 | FIXED at the single private **seam** all three funnel into, not at the reported lines (PR #185) |
| ✅ | `larpingapp`, `scholiq` | fixed earlier the same session |
| ✅ | `nldesign` | genuinely clean, 0 sites |

⚠️ Earlier confirmed instances: **larpingapp** (enforcement silently off, POST 201→422)
and **scholiq** (`resolveSlug` returned `''` for every entity, so 10 listeners rejected
every object). **Both had a test DOUBLE that declared the method concretely — inverting
the very predicate under test.**

## Blind spots — why the table above is a floor

- **30 `method_exists($x, $variable)` sites across 10 repos** are invisible to a
  literal-name grep. **decidesk's real defect is one of them.**
- `getId` was excluded by assumption until the control failed.
- ⚠️ **~20 findings DOWNGRADE to dead code**: `ObjectEntity::getObject()` always injects
  `id => uuid`, so most `getUuid` probes have a working fallback.
- ⚠️ **The first scan read LOCAL WORKING TREES, not canonical refs** — shillinq was
  briefed as a live defect and was already fixed upstream. Always
  `git show origin/development:<path>`. Same error as
  [[canonical-repo-not-local-checkout]].

✅ **Fix method that worked**: fix at the **single private seam** the sites funnel into,
not at each reported line; **record the prediction before running** ("reverting turns
exactly 3 of 7 new tests red" → observed exactly those 3, with the fail-closed control
staying green); and **re-run gates AFTER committing** — the first run printed
`SCOPE WAS EMPTY` and its green was vacuous.
