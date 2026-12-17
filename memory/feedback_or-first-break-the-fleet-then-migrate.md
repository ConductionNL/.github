---
name: or-first-break-the-fleet-then-migrate
description: Ruben 2026-11-10 (SIG audit day) — refactor OpenRegister freely and BREAK the fleet; OR stays out of the App Store until the fleet is migrated to OR's new surface; fleet callers are not a block reason for OR PRs
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

**Decision (Ruben, 2026-11-10 04:50Z, SIG audit day):** do all the OpenRegister work first and break the fleet. OR is simply not released to the App Store until the fleet is migrated. Then do the fleet work. "We have tokens to spare and cloud and local lanes free, so no reason not to begin immediately."

**Why:** the fleet reaches into OR internals (about 260 imported OR classes, 627 `instanceof`/`catch` sites, dynamic `method_exists` / `$obj->{$verb}` calls in dossiq and stackiq, see [[other-apps-call-openregister-by-class-name-lookups]]). Keeping OR compatible with that meant every OR refactor carried shims and *With delegates, and six SIG refactor PRs were blocked on 2026-11-10 for "fleet caller". Shims in OR are dead weight in the app SIG measures; the right long-term shape is ADR-022 ([[leaf-first-no-duplication]]): apps consume OR's public contract, OR's internals are free.

**How to apply:**
- A fleet caller is NOT a block reason for an OR PR. Reviewers record the broken call under FLEET-PHASE TODO in `~/memcap-work/sig/STATE.md`; the PR body lists them under "Fleet callers".
- No new OR-side compat delegates / `*With` variants for fleet callers; merged ones get removed in a later OR wave.
- Fleet migration runs per app, as lanes, from the FLEET-PHASE TODO plus the PR-body lists, after the OR waves land. Inventory at `~/memcap-work/sig/fleet/`.
- No OR App Store release (no v* tag on `stable*`) until the fleet lanes are green. See [[develop-on-main-with-stable-version-branches]] for the branch model.
- This supersedes the 2026-11-10 lesson's "restore the signature" step in [[other-apps-call-openregister-by-class-name-lookups]]: the grep stays (to produce the list), the restore does not.

2026-11-10 ~09:15-09:40Z (Ruben, via AskUserQuestion): the rule covers CONTRACTS too, not just calls. Kernel/Contracts interfaces, LifecycleActionInterface (learniq implements), BulkActionInterface (dossiq), IFlowNode (integriq/dossiq/hermiq/humaniq/filinq nodes), and the Bootstrap::register boot API may all change even though fleet apps then fail to LOAD; list implementers under "Fleet callers" and migrate them in the fleet phase. Goldens/guards that pin a call shape may be reworked as long as the asserted outcomes stay identical. Exception: ObjectHandler::needsExtraction keeps its unused force flag.

2026-11-10 ~10:10Z (Ruben, AskUserQuestion): even lib/Contract/ObjectServiceInterface (the main public API: find 874 fleet sites, saveObject 1,192, ~2,400 total) breaks NOW, all 19 methods; he chose this over a cheap-ones-first split. The fleet phase therefore needs a scripted per-app migration of these calls.
