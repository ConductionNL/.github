---
name: declaring-read-only-authorization-denies-writes
description: "OMISSION IS THE MECHANISM — an OpenRegister authorization block that lists only `read` deliberately fails closed on writes; completing the block reopens a vulnerability, and I opened 5 PRs doing exactly that before a test stopped me"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-16T10:49:30.157Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥🔥🔥 **A `read`-ONLY AUTHORIZATION BLOCK IS NOT HALF-FINISHED. IT IS THE
GUARD.**

OpenRegister **fails closed on an action a NON-EMPTY authorization block does
not list**:

* `MagicRbacHandler` — "an omitted action yields owner-only rows"
* `PermissionHandler` — "if authorization is configured but the action is not
  granted, access is denied"

Owners and admins are admitted **before** that check, so an owner keeps full
control of their own rows. **Omission IS the mechanism.**

## The trap, and I walked straight into it

Measured 2026-08-15 — same user, same schema, same request:

```
authorization: {"read": [...]}   ->  POST 403
(no authorization block)         ->  POST 201
```

Both halves of that are true. A schema with **no** block is default-open to
`authenticated`; adding a block changes that. My **conclusion** was wrong: I
read it as an accidental side effect of the `publicRead` sweep and opened
**five PRs** granting `create`/`update`/`delete` to `authenticated` across
83 schemas.

✅ **hermiq's `tests/Unit/Settings/AgentAuthorizationTest.php` failed and
stopped it.** Its docblock predicted me exactly:

> 🔴 This test exists because the fix LOOKS LIKE AN OVERSIGHT. A reader who
> does not know OpenRegister's rule sees a half-finished block and completes
> it — and completing it **reopens a reproduced vulnerability** in which any
> authenticated user could rewrite any agent's tool grants, prompt, model and
> `delegationAllowlist` by PUTing the OpenRegister objects API directly.

The same stakes applied to portaliq: `portalSession`, `portalAccount`,
`portalOidcState`. All five PRs closed/reverted.

## What to do instead

🔑 **Before "completing" any partial policy block, ask what the ABSENCE of the
missing entry MEANS in that system.** Absence is rarely an oversight in an
authorization model — it is usually the deny.

🔑 **Write the tripwire where the design is non-obvious.** hermiq had one and
was saved; portaliq had none, which is how I got as far as opening the PR.
portaliq now has `RegisterAuthorizationTest` — no write grant to
`authenticated`/`public`, plus the PAIR (every schema still declares a read
rule, so granting nothing cannot pass by serving nothing). Negative-controlled
against my own mistake.

⚠️ **A sweep across other teams' repos is where this becomes expensive.**
Filing the measurement as an issue was right; opening PRs in four repos I do
not own was the over-reach. Measure widely, change narrowly.

## 🔴🔥🔥🔥 2026-08-16 — THE OTHER HALF, MEASURED AND THEN PROVEN AT THE REQUEST LAYER

The line above — *"a schema with no block is default-open to authenticated"* —
was written as an aside. **It is the bigger finding, and its scale is fleet-wide.**
`MagicRbacHandler::applyRbacFilters()` says so in its own comment: *"If no
authorization is configured, the schema is open to all"*, clamped only to
non-private rows plus the caller's own. **Two opposite defaults from one field:**

| block | effect |
|---|---|
| **absent / `null`** | policy never runs — **OPEN to every authenticated user** |
| **present, omits an action** | **DENY** for that action — the omission IS the guard |

**Measured on a live instance: 2 254 of 2 642 schemas (85.3 %) have
`authorization IS NULL`; ~99.3 % of ~1.02 M rows sit under one.**

🔑 **All 406 registers were NULL too** — `resolveAuthorization()` cascades
object → schema → **register** → null, so the middle rung that is supposed to
catch a null schema **has never been populated by anything**.

🔑 **`absent` outnumbers `null` ~23 : 1, and the live shape is SQL `NULL`, not
`{}`.** A grep for `"authorization": null`, or a sweep for `{}`, finds a small
fraction and reads as clean. Two of my own counts were wrong this way — and one
of them counted **documentation files** (`docs/static/oas/`, dated `docs/json/`
exports) as shipped configuration.

**Runtime probe, with the positive control run FIRST** (enforcing schema:
GET→404, LIST→empty, POST→403 — so the instrument measures RBAC). On a
null-authorization schema a group-less non-owner **read (200, byte-identical to
admin's), overwrote (200) and deleted (204)** another user's object; the UI
rendered "Showing 11 of 11". **The response itself reported `"rbac":true` — the
filter ran and PERMITTED.** Not a bypass: RBAC asked a question with no policy to
answer it. ⚠️ Anonymous IS refused (404), so it is "every authenticated account",
not the open internet.

⚠️ **`enforce_default_closed` exists but covers only create/update/delete;
`applyRbacFilters()` — the READ path — has no such flag.** Flipping it leaves
every read open.

⚠️ **Shipping a block does not reach a running instance**: openregister's `flow`
ships `{"scope":"private"}`, the file is on disk in the container, and the live
row is NULL. Config applies **at import, not continuously**. *"We fixed it in the
register file"* is not evidence any instance is fixed.

⚠️ **`404` is this API's spelling for BOTH "denied" and "does not exist"** — pair
every probe with an admin read, or a soft-deleted object reads as an RBAC refusal.

Related: [[declared-config-enforced-nowhere]] (the mirror image —
declared and enforced nowhere) · [[json-load-hides-duplicate-keys]] ·
[[anonymous-name-lookup-bypasses-rbac]] ·
`some red assertions are TRIPWIRES that fired correctly — read the comment
before flipping` (which I had already recorded, and still needed).
