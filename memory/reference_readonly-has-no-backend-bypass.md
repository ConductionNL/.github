---
name: readonly-has-no-backend-bypass
description: "OpenRegister enforces schema readOnly:true inside saveObject() with NO bypass for backend callers — so marking a lifecycle status field readOnly breaks every transition"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T21:03:01.798Z
  hub: hub_platform
  visibility: public
---

`ObjectService::saveObject()` calls `enforceReadOnlyOnUpdate()` unconditionally
on the UPDATE path → `validateReadOnlyConstraints()` rejects any property
declared `readOnly: true` whose value CHANGED:

> `Cannot modify readOnly properties: approvedBy, approvedAt`

🔴🔥 **There is NO bypass parameter and no service context.** `TransitionEngine`
writes new lifecycle state through the same `saveObject()`
(TransitionEngine.php:343, :703), so **marking a `status` field `readOnly` would
break every submit / approve / reject transition in the app.** I nearly rolled
that across 16 apps as "mark all 459 machine-owned fields readOnly"; checking
the write path first is what stopped it.

So the mechanism map is:

| need | mechanism | enforced |
|---|---|---|
| immutable after create (`uuid`, `tenant_id`, `correlationId`) | `readOnly: true` | server **and** client ✅ |
| backend-writable, user-read-only (`status`, `approvedBy`, counters) | widget `overrides.<f>.editable:false` | **client only** ⚠️ |
| hide entirely | widget `exclude` | client only |

🔑 Two exemptions make `readOnly` safe to add:
- **not enforced on CREATE** — `validateReadOnlyConstraints()` returns early
  when there is no stored object, so seeders and importers are unaffected;
- **an unchanged value is never a violation** (`$attempted === $stored`), so
  repair steps and re-saves keep working.

⚠️ It reads **top-level schema properties only** (`collectReadOnlyPropertyNames`
iterates the schema's own `properties`), so marking a NESTED property of the
same name is unenforced — and was an unintended edit when a name-only matcher
found `targetCase.uuid`.

🔴 **`x-openregister-readonly-when` is CLIENT-ONLY** — zero PHP references; only
`CnObjectDataWidget` honours it, and it is conditional on another field's value
(`{field, equals|in}`), so it cannot express "never user-editable". OpenRegister
has **no server-side "backend may write, user may not" marker**. That gap is
why ~300 of the 459 fields can only be fixed at the surface.

Fleet baseline 2026-08-20: **459 machine-owned fields editable, 12 marked
`readOnly` across 19 apps.**

Related: [[a-body-widget-short-circuits-the-typed-page-component]], [[or-gotchas]].

- 2026-10-11 harvest (session 996cca68, dossiq#3634 and #3745): the same check bites a service that READS an object, lets a listener or engine write a readOnly field on it (dossiq's term engine mirrors `deadline`/`statutoryDeadline` onto the case), and then saves its stale copy: OpenRegister refuses with "Cannot modify readOnly properties" and the HTTP call 500s while the side effect already happened (suspend paused the term but never marked the case suspended). Fix: re-read the object after the side effect and apply only the fields the gesture itself sets; a fallback write must send only the fields it adds, never the whole object.

**Changed 27 Oct 2026 (openregister #4916, dossiq payment job):** the empty payment state on :8080 was this rule: the payment background job's write to a readOnly field was refused and the job swallowed the error. Decision ("option A"): readOnly means clients may not write a field, not that the server cannot. Since #4916 readOnly blocks client writes only, and a trusted system operation may write it (tests prove a client still cannot); dossiq's payment job writes as such a system operation. Check the current code before relying on either the old "no bypass" text or this change. #4916 was merged with lint, phpcs, phpmd and tests green but its psalm run cut off by a laptop standby.
