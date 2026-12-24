---
name: verify-a-contract-against-the-tree-the-app-resolves
description: "Before deleting a method_exists()/instanceof back-compat guard, find which file the app's autoloader actually maps the contract to — a sibling app's stub proves nothing"
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-20T21:06:28.390Z
  hub: hub_platform
  visibility: public
---

Clearing PHPStan 2 `alreadyNarrowedType` findings means deleting `method_exists()`
and `instanceof` guards that the analyser proves always-true. That deletion is only
safe if the contract really declares the method **in every tree where the code runs**.

**I nearly got this wrong in openbuild.** I grepped for
`*/OpenRegister/Contract/ObjectServiceInterface.php`, found `runAsSystem` at line 384,
and treated it as proof. The file I hit was **`shillinq/tests/stubs/…`** — a *different
app's* hand-maintained stub. It says nothing about openbuild, and a stub the fleet
writes itself can never be evidence about the dependency the fleet consumes.
See [[a-gate-that-supplies-the-condition-it-tests]]: a probe must reach its subject the way shipping code does.

## The procedure

1. **Find what the app actually resolves**, not what `find` happens to hit:
   ```
   grep -rn "<Namespace>" vendor/composer/autoload_psr4.php vendor/composer/autoload_static.php
   ```
   In openbuild `OCA\OpenRegister\Contract\` mapped to
   `vendor/conduction/hydra-gates/hydra-gates/contracts` (the gates package shadows the
   app namespace — [[hydra-gates-vendored-contract-shadows-the-real-one]]), while bare `OCA\OpenRegister\` mapped to
   `tests/Stubs`. Neither is the real app.
2. **Check the canonical repo on EVERY branch a deployment could run** —
   `git show origin/main:lib/... ` *and* `origin/development:lib/...`. `main` trails
   `development` by ~1000 commits, so "development declares it" is not enough.
3. **Ask whether the old tree can run this code at all.** This is what settled it:
   `openregister@main` ships **no `Contract` namespace whatsoever**, so a constructor
   type-hinting `ObjectServiceInterface` cannot have its dependencies resolved there.
   An install too old to have the method is also too old to boot the app — so the
   fallback branch was unreachable and deleting the guard changes nothing.

That third step is the general form: **a back-compat guard is only live if the old
version it guards against can actually reach the guard.**

## Where the answer went the other way

- hermiq's `OrganisationMapper::getActiveOrganisationWithFallback()` — declared on the
  stub *and* `origin/main` *and* `origin/development`. Dead guard, safe to delete.
- hermiq's `MailReadService` `class_exists()` on `OCA\Mail\…` — PHPStan proves it
  always **FALSE**, because the Mail app is absent from analysis. The probe is what
  makes the optional dependency safe; deleting it turns "not installed" into a
  container exception. That one gets an ignore scoped to the file **and** the
  identifier, never a deletion.

**Always-true and always-false findings on the same run mean opposite things: one is
dead code, the other is a soft dependency the analyser cannot see.**

Related: [[a-stub-whose-path-and-namespace-disagree-never-loads]], [[test-doubles-pinned-to-a-signature-that-moved]], [[verify-the-premise-before-hunting-the-cause]].
