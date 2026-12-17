---
name: write-only-capability-listed-by-a-narrower-set
description: "A create path and its list path keyed off different type sets makes a capability WRITE-ONLY — mintable, invisible, unrevocable. Found in OR object sharing 2026-08-03."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-03T21:14:15.318Z
  hub: or-gotchas
  visibility: public
---

**OR `ObjectSharingService::listGrants()` iterated `GRANTABLE_TYPES` (user, group, remote, remote_group), so `TYPE_LINK` and `TYPE_EMAIL` were never listed.** `createLink()` minted a working public link that appeared nowhere in the panel → no row → **no revoke control**. The only way to withdraw a live public link was raw SQL or core's Files UI. Fixed by a separate `LISTABLE_TYPES` (strict superset) — *not* by widening `GRANTABLE_TYPES`, since `type: "link"` at the grant endpoint must stay refused. `revoke()` needed no change: it resolves by id + checks the folder, consulting neither list. (or#2311)

🔑🔥 **A capability you cannot SEE is a capability you cannot REVOKE** — the worse half of an access-control surface. Whenever a create path and a list path key off different vocabularies, ask which things can be made but not seen.

🔑🔥 **The UI was innocent and looked guilty.** The component already shipped a `LinkVariant` icon and an "Anyone with the link" label for exactly those rows — built expecting the server to report them. The missing half was server-side. Don't start debugging at the surface that renders nothing.

🔑🔥 **Only an e2e that drove the REAL control found it.** The HTTP spec mints its own link and revokes it *by id*, so it was green over this the whole time. The UI test's create passed, the anonymous redeem passed, and it timed out waiting for a revoke button that did not exist. See [[test-through-ui-not-api]].

⚠️ Two constants that must stay related will drift. Pin the **relationship** (every grantable type is listable; listable is a *strict* superset), not the two lists separately.

⚠️ When writing the control test, check your discriminator is real: asserting the row text contained the group name proved **nothing** — under the broken behaviour the share went to a nonexistent *user* called `e2e-grantees` and displayed the same string. The discriminator was access measured **as a group member named nowhere in the grant**. Related: [[mcp-bridge-drops-undeclared-descriptor-keys]] (a fixture mirroring the real thing key-for-key).
