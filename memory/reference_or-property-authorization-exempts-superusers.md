---
name: or-property-authorization-exempts-superusers
description: "OpenRegister property-level authorization is bypassed unconditionally by Nextcloud superusers, so no property rule can make a field flow-owned"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-10T19:39:08.641Z
  hub: or-gotchas
  visibility: public
---

OpenRegister's property-level `authorization` block CANNOT be made to refuse a
Nextcloud superuser. `PropertyRbacHandler` bypasses it in two independent
places, both on `development` as of 2026-09-10:

- `getUnauthorizedProperties()` opens with `if ($this->isAdmin() === true) { return []; }`
- `checkPropertyAccess()` opens with `if (in_array('admin', $userGroups, true)) { return true; }`

`isAdmin()` is plain membership of the `admin` group.

**Why it matters.** A leaf app that wants to declare a field flow-owned or
calculated (a derived output no client may set directly) cannot express that.
The rule holds for every ordinary group and evaporates for the superuser, with
no error and no audit event. The resulting object is inconsistent rather than
merely edited: in decidiq's case a Decision published without passing the
eligibility gates or emitting the activity event.

**The two other things to know before writing such a rule:**

1. **Empty rules mean OPEN, not closed.** `checkPropertyAccess()` returns
   `true` when the action's rule list is empty, so `"update": []` grants
   rather than denies. To deny you must name a group nobody holds. There is no
   reserved deny token. Requested as ConductionNL/openregister#3596.
2. **A rule cannot distinguish the flow from a direct write** unless the flow
   passes `_rbac: false`. `SaveObject` skips property RBAC entirely on that
   flag. Without it the flow runs as the acting user and is judged identically
   to a hand-written API call.

**Check the object level first, or the rule is inert.** A property rule only
bites for principals who can already update the object. If the register grants
`update` to exactly the groups you were going to allow, the rule guards nobody.
Read the register row's `authorization` before writing one.

**Deployability:** a property-level change does NOT need a schema version bump.
`ImportHandler::schemaContentDiffers()` compares `properties` order-insensitively
and applies the update on the content-differs path. The REGISTER row has no such
escape and does need the bump.

Related: [[a-guard-test-must-be-mutation-checked]] ·
[[a-validator-that-passes-scalars-turns-a-blocking-rule-into-an-open-door]] ·
[[or-gotchas]]

- Empty rules mean different things at the two levels (19 Sep 2026, openregister #3962):
  - At SCHEMA level, an empty rule list means denied (fail-closed).
  - At PROPERTY level, an unnamed or empty action means "no extra restriction here". That narrows the object check; it does not grant access to everybody.
- All 8 property-level blocks in the fleet are partial (decidiq BoardEvaluation.lifecycle; stackiq contactPerson.roles, organization.contactpersonen, usage.interneAnnotation). Harmonising them to fail-closed would make every unnamed action unwritable, and a test now goes red on that harmonisation.
- Sharp case: a property that restricts `read` and is silent on `update` can be written blind by someone who cannot read it.
- A second limit (8 Oct 2026): field-level authorization cannot express "may append to a list but not change an entry". learniq `proctoring-session` let a learner set `reviewDecision` on their own flags. The fix (learniq #1843) is a pre-write listener, `lib/Listener/ProctoringFlagReviewGuard.php`. It matches flags on `flagId`, and the server sets `reviewedBy`/`reviewedAt` itself.
