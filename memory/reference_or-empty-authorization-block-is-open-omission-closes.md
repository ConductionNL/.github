---
name: or-empty-authorization-block-is-open-omission-closes
description: "An OpenRegister schema with no authorization block is OPEN for update — any authenticated user can rewrite any object. A non-empty block closes an action by OMITTING it, which reads like an unfinished block."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-08-16T17:02:46.492Z
  hub: or-gotchas
  visibility: public
---

**A schema that declares no `authorization` block is DEFAULT-OPEN for `update`.**
Reproduced on hermiq's `Agent` (2026-08-03): created an agent as `admin`, then
`PUT /apps/openregister/api/objects/hermiq/agent/{uuid}` as a DIFFERENT user →
**HTTP 200**, `owner` and `authorization` unchanged, `tools` replaced with the
attacker's list. A non-owner granted an agent irreversible external mail. The
same PUT also carried `prompt`, `model`, `requiresApproval`,
`delegationAllowlist`.

🔑🔥 **A guarded controller proves nothing if the app does not use it.**
hermiq's `ToolOversightController` WAS owner-guarded — but `AgentFormModal.vue`
writes via `store.saveObject()` → the OpenRegister objects API and never reaches
it. Trace the path the UI actually takes, not the endpoint that looks
authoritative. UI text ("Only the owner can change tool grants") is not
enforcement.

**The fix closes writes BY OMISSION:**
```json
"authorization": { "read": ["authenticated"] }
```
OpenRegister fails closed on an action a NON-EMPTY block does not list —
`MagicRbacHandler`: *"an omitted action yields owner-only rows"*;
`PermissionHandler`: *"if authorization is configured but the action is not
granted, access is denied"*. Owners and admins are admitted BEFORE that check.
⚠️ This looks like a half-finished block. Guard it with a test asserting the
write actions stay ABSENT, and negative-control that guard by adding
`"update":["authenticated"]` and confirming it fails.

⚠️ **`scope: private` is NOT the lever for "shared read, owner-only write".** It
is a single key covering EVERY action (`ObjectScopeResolver::declaredScope`),
admitting only owner + admins (`admitsUnconditionally`), so it closes reads too.
Its "invited principals" means OpenRegister *object grants*, which an app must
write explicitly — hermiq shares via its own `invitedUsers`/`groups` fields
checked in PHP and never projects them, so `private` would have broken sharing
in the same commit that closed the hole.

🔑 **Verify an RBAC fix FOUR ways, not one.** non-owner write DENIED · non-owner
read STILL WORKS · owner write STILL WORKS · stored data unchanged after the
refused attack. "Non-owner denied" alone cannot distinguish a working fix from
one that denies everybody.

⚠️🔥 **FLEET-WIDE, not just hermiq:** `openregister.enforce_default_closed`
defaults `false` and was unset on the dev instance, so EVERY apps-extra schema
shipping an empty `authorization` block has this shape. Flipping the flag is a
breaking change whose failure mode is a silently-stopping write — declare-then-
flip is expand/contract; flip-first is an outage. Unresolved ADR-level call.

⚠️ `occ maintenance:repair` leaves the instance in **maintenance mode** — every
subsequent request returns connection failures (HTTP 000) that look like the
thing you just changed. `occ maintenance:mode --off`.

## 2026-08-16 — confirmed at scale in docudesk, plus four new specifics

**20 of 21 docudesk schemas had NO cascade** (docudesk#618 → PR #631). Same shape,
much wider than hermiq's one schema.

🔑 **CHECK THE REGISTER LEVEL TOO.** `PermissionHandler::resolveAuthorization()`
falls back to the **register's** `authorization` when the schema has none. "20
schemas open" is only true if the register row is also NULL — verify with
`SELECT "authorization" FROM oc_openregister_registers` (Postgres: `authorization`
is reserved, quote it; and `LEFT()` needs `CAST(... AS text)`).

🔴 **It is a WRITE exposure, not just disclosure.** Two ordinary users in no groups,
same org: bob **read** alice's template (200), **OVERWROTE its content** via PUT
(200), and duplicated it. Prove the write, not only the read — "IDOR" understates it.

🔑 **The owner bypass is UNCONDITIONAL and enforced SQL-side too**
(`MagicRbacHandler::ownerAdmitConditionsSql`). So restricting `update`/`delete` on
EVERY schema closes cross-user writes with **no read-path outage** — creators keep
full control of their own objects. That is the cheap, safe half; restrict `read`
only where you can justify and test it.

🔑 **A read denial through `ObjectService::find()` surfaces as 404, not 403** — so
it is not an existence oracle for free. An `update` denial surfaces as an explicit
403 with the schema title.

⚠️ **The register's own changelog can VETO your cascade.** docudesk v7.7.0 records
that restricting `prohibitionOverrideAudit.create` re-breaks a fail-closed path and
500s every acknowledged override. **Read the version history before deciding.**

🔴🔥 **A `str_contains` check for a group name PASSES a typo that is a PREFIX.** My
coverage test asserted every named principal appears in the decisions doc; the
planted typo `docudesk-template-editor` passed, because it is a prefix of
`docudesk-template-editors` — **the exact failure mode the assertion existed for.**
`\b` is unusable (`_` is a word character, `-` is not); use explicit lookarounds:
`/(?<![A-Za-z0-9_-])TOKEN(?![A-Za-z0-9_-])/`. A misspelt group denies everyone and
logs nothing, so it is indistinguishable from a working control.

✅ OR **auto-provisions declared groups** create-only on import, ahead of the
content-hash skip — declaring `docudesk-financial-admins` created it, empty.
✅ `ImportHandler::schemaContentDiffers()` DOES compare `authorization`, so an
authorisation-only edit is not skipped for an unchanged schema `version` — but bump
`info.version` anyway, that is the app-level gate.

Related: [[or-per-object-authorization-leaks-on-list]],
[[shared-e2e-job-never-succeeded-and-irepairstep-rbac]],
[[or-declared-group-provisioning]],
[[declaring-read-only-authorization-denies-writes]],
[[annotation-only-schema-change-never-deploys]].

- "No authorization block = open" holds only when the REGISTER has no block either. OpenRegister applies the register-level block when a schema has none (`PermissionHandler.php:2861-2876` at 555af72), in both the single-object check and the list filter. learniq's Session schema has no block of its own and is still protected by `learniq_register.json:154-162`. Before claiming a schema is open, read the register's authorization too. See [[openregister-schemas-without-own-auth-ignored-the-register-block]].
