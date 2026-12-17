---
name: register-slugs-are-documented-as-frozen-and-integriq-renamed-its-own
description: "fleet policy records OpenRegister register slugs as frozen forever, but integriq ships a repair step renaming its own slug openconnector to integriq, so a consumer pinned to the old slug reads zero rows silently"
metadata:
  node_type: memory
  type: reference
  hub: hub_blast-radius
  visibility: public
---

🔴🔥**THE POLICY SAYS REGISTER SLUGS ARE FROZEN FOREVER. INTEGRIQ RENAMED ITS
OWN.** Both halves are true at once and the contradiction is unresolved:

- `CLAUDE.md` / [[fleet-iq-renaming]]: "Frozen forever per app:
  OpenRegister register slugs, and any literal already written into stored data."
- `integriq/lib/Repair/MigrateRegisterSlug.php` ships
  `SLUG_MAP = ['openconnector' => 'integriq']`
- `integriq_register.json` declares `"slug": "integriq"`
- 31 of integriq's own frontend URLs read `/api/objects/integriq`

🔑 **So a consumer pinned to the old slug reads ZERO ROWS on a migrated
instance, silently.** Not an error, not an empty state with a reason: an empty
list. This is the same failure shape as
[[the-fleet-rename-took-cross-app-bindings-dark-everywhere]], one
layer down in the data.

## ⚠️ How this got into a gate as a RULE

An agent building the stale-fleet-app-id gate read integriq's *other* repair
step, `MigrateAppConfigKeys`, whose docblock says the slug is deliberately not
renamed. **The docblock is stale.** The rule excluded slug references entirely,
so the gate was hiding exactly the breakage it existed to find.

🔑 **The lesson the agent named: it generalised from a COMMENT rather than from
CODE.** A docblock is an assertion about the world at the time it was written,
and this repo has several that outlived their truth →
[[reference_an-exclusion-outlives-the-code-it-cites]].

**Current handling:** slug references are REPORTED under their own heading with
their own count, kept out of the main total because the fix is a migration probe
rather than a literal swap, and the advisory states the contradiction rather than
resolving it. A test asserts the advisory names `MigrateRegisterSlug`, so the
stale rationale cannot come back.

⚠️ **Do not "fix" a slug reference by swapping the literal.** Whether the target
instance has migrated is a runtime question, and both slugs are live across the
fleet right now.

- The "contradiction is unresolved" line is now wrong. Resolved about 10 Sep 2026: Ruben ruled "Slugs are renameable".
- The fix is a probe, not a literal swap. OpenRegister ships `RegisterSlugResolverInterface` / `RegisterSlugResolution::isResolved()`. It lives in OR because slugs live in OR's table, and app-id repair and slug repair run independently, in either order.
- Adopted in pipelinq, openbuild/buildiq, shillinq and hermiq (needs hydra v1.18.0).
- Traps:
  - The old slug is not always the old app id (stackiq migrated `voorzieningen`).
  - learniq names its step `RenameRegisterSlug`; the other apps use `MigrateRegisterSlug`.
  - Only a migrated-instance test catches a pinned slug, because the unmigrated case passes.
  - Static guards missed `($data['register'] ?? 'openconnector')` and prefixes built with `sprintf('buildiq-%s-%s')`.
  - decidesk pinned the slug positionally in `ownsParticipant()`, an authorization check that 403s on migrated instances.
- Ruben ordered the remaining 563 canonical pins in 7 apps fixed through the resolver. Measure them with `RegisterSlugPinTest` first.
