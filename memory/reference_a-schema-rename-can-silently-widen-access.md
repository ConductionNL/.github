---
name: a-schema-rename-can-silently-widen-access
description: Renaming an OpenRegister schema drops its authorization block unless you copy it, and the fallback is the register baseline's PUBLIC read — no error, nothing visibly different.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`PermissionHandler::resolveAuthorization()` uses a schema's OWN `authorization`
block when it has one and falls back to the REGISTER baseline when it does not.
decidiq's baseline grants `read` and `list` to `public`.

So a rename that declares the new schema without copying the block does not fail,
does not warn, and looks identical in every list: the data simply becomes readable
by anonymous visitors, ignoring whatever `publicationDate` match the old block
enforced. Renaming `Geschenk` → `DeclaredGift` and `Geheimhouding` →
`ConfidentialityRestriction` would have published members' declared gifts, outside
roles and confidential items.

🔑 **The block is at the schema's TOP LEVEL, not under `x-openregister`.** I
checked `x-openregister.authorization`, got `null` for both, and reported "neither
has one" — wrong place, wrong conclusion.

🔑 **RegisterAuthorizationTest counts schemas carrying their own block, and the
count moves on every rename.** Do not just bump the number: check the blocks
match, then add the pair to the inheritance test, which asserts byte-for-byte
equality and is proven to fail when a block is removed.

Retiring the source non-destructively means BOTH definitions carry the block, so
the count goes up by one per rename, not zero.

Related: [[gate-106-cross-app-schema-slug]], [[or-gotchas]].

- The other direction, 27 Sep 2026: I told Ruben that any signed-in user could read 25 learniq schemas that had no authorization block (learniq#963). A live read disproved it. The register's `roles.read-write` cascade applied: a user in no group got 0 rows. The real defect was that staff could read every row and learners could not read their own.
- An access claim from code reading needs a live read with a throwaway user and a control before it reaches Ruben. openregister#4078 was handled that way: 1390 soft-deleted rows were visible via `/api/deleted` to a no-group user who got 0 on the normal list.
