---
name: renaming-a-schema-slug-has-nine-hiding-places
description: A schema-slug rename hides in nine shapes; a grep for the obvious two ships a silent 404, and the import never removes the old row.
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

Renaming an OpenRegister schema slug across the fleet (2026-09-01, 11 apps, 23
PRs). Each shape below was found only AFTER a green local check, most of them
by CI or by e2e, and each cost a round.

**The nine places a slug hides.** Grepping `"schema": "<slug>"` and `$ref`
finds two of them.

1. `"schema": "<slug>"` in a manifest or register  ← the obvious one
2. `"$ref": "<slug>"` relations  ← the other obvious one
3. **`"schemaSlug"`** in `deepLinks[]`. Different key, same meaning. humaniq.
4. **`const *_SCHEMA = '<slug>'`** — buildiq had TEN, one per service.
5. **URL literals**: `'/apps/openregister/api/objects/<app>/<slug>'`. buildiq
   had 16 across 11 Vue files. Every PHP test passed; the UI would have 404'd.
6. **`searchObjectsBySlug(reg, '<slug>')`** and **`schemaMapper->find('<slug>')`**
7. **object-type maps**. stackiq's SettingsService keys config by object type
   and its own comment says the type IS the slug, warns that an unmapped one
   already killed the ratings feature once, and the map appears THREE times.
8. **the register's own `schemas: []` list**, and `register.d` fragments.
9. **test and CI fixtures**: Newman `{{...Schema}}` variables, `ci-seed.sh`
   assertions, Playwright specs, e2e seed scripts, and fakes keyed by schema.

🔑 **Grep case-insensitively.** learniq's Vue called `objects/learniq/Application`
with a capital A while the register declared lowercase; resolution had been
case-insensitive enough to hide the key/slug split until the slug moved.
Development E2E caught it, nothing else did.

⚠️ **Whether the dict KEY moves with the slug is PER APP. Measure it.**
`key == slug` for 112/113 in shillinq and for every schema in dossiq, stackiq
and humaniq — there the key moves too. In larpinq and buildiq the key is
deliberately short (`item`/`larping_item`), so it must NOT move. Renaming the
key blindly reshapes a nested PROPERTY with the same name: an unanchored
rename hit four `location` properties in dossiq. Anchor on the schema-entry
indent.

⚠️ **A `register.d` fragment declares nothing.** It addresses a schema by dict
key and carries no `slug`. Reading that key as a claim reported larpinq as
still owning `skill` three days after the rename.

🔴 **THE IMPORT NEVER REMOVES THE OLD ROW.** `ImportHandler` UNIONS the
freshly-imported schema ids into the register's list, so deleting a schema from
a descriptor leaves the row, its magic table and its register link in place
forever. That is how a cross-app collision survives the change meant to end it.
Built `occ openregister:schemas:prune-retired --app <app> --slug <slug>` for
this (openregister#3248): app-scoped so it cannot reach another app's same-slug
row, dry-run by default, refuses a schema that still owns objects.

🔑 **Bump `info.version`**, or the descriptor never reaches an existing install.
For a fragment-based register also bump `components.registers.<x>.version`:
`importRegister()` skips "as existing version is newer or equal", so a frozen
register version means later fragments never land.

Prevention is [[gate-106-cross-app-schema-slug]].
