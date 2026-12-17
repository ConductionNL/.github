---
name: a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema
description: "OpenRegister schema slugs are NOT unique instance-wide; an unscoped SchemaMapper::find(slug) picked another app's `task` schema, so dossiq wrote tasks and merged its calculations into a foreign register, silently."
metadata:
  node_type: memory
  type: reference
  originSessionId: ecc457a5-7782-4e05-93c5-01a7902a94e9
  modified: 2026-09-02T13:18:01.747Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**A schema slug is not unique across OpenRegister.** Measured 2026-09-02 on the dev
instance: **three** schemas carried the slug `task` (ids 52, 146, 173) and only
**173** belonged to dossiq's register 23. `SchemaMapper::find('task', …)` is
instance-wide and returned **52**, an InterneTaak schema owned by another app.

🔑 **`SchemaMapper::findBySlugInIds($slug, $register->getSchemas())` already exists
in OpenRegister for exactly this.** Its own docblock names the bug. Leaf apps had
not adopted it.

## It broke two things, both silently

1. `SchemaKeyReconciler` wrote `task_schema = 52`. All **7** consumers that create
   or read case tasks (flow human steps, reassignment, work queue, substitution,
   transition task creation, checklist guard) wrote into a foreign register. The
   Tasks page read **0** rows, which is indistinguishable from "no data".
2. `SchemaAnnotationReconciler` merged dossiq's `x-openregister-calculations` onto
   that same foreign schema:
   - `schema 52 (foreign)` → isTerminalStatus, daysUntilDue, daysOverdue
   - `schema 173 (dossiq)` → blocksCase only

   So `isTerminalStatus` never materialised on our tasks. All 7 completed tasks
   read `false`, and every widget filtering `isTerminalStatus = false` kept showing
   finished work. `daysUntilDue` did not exist to extend → blank columns.

⚠️ **ONE FIX IS NOT THE CLASS.** I fixed the key reconciler first and the widgets
were still wrong. The second call site is what actually caused the visible symptom.
Grep for **every** `->find($slug` before declaring it fixed. See [[fixing-one-instance-of-a-defect-class]].

## The fallback must survive

Do NOT make the register-scoped lookup mandatory. dossiq deliberately points
`appointment` (548), `location` (538) and `catalog` (1115) at schemas owned by
other apps; those slugs are unique instance-wide. Measured: **107 of 111** schema
keys already resolved inside register 23, those three are intended, `task` was the
only real collision. Removing the fallback blanks all three.

## Repairing an instance after the fix

Materialised calculations only compute on save, so fixing the schema is not enough:

- `occ openregister:rematerialise-calculations <register> <schema>` exists, but
  ⚠️ **it runs as Anonymous under occ and RBAC rejects every write** ("Touched 7 …
  failed 7"). Re-save with an impersonated admin via `IUserSession::setUser()`.
- ⚠️ Case rows may be **archival-immutable** (`x-openregister-archival`), so you
  cannot delete or even rename one to re-trigger a seed.

🔑 The proof the fix holds is that **re-running both reconcilers writes 0 and 0** —
that shows nothing re-pollutes the foreign schema. See [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

Related: [[i-measured-the-wrong-version-three-times]], [[hub_blast-radius]].

**Seeds too (2026-10-01, openregister#4235):** `ImportHandler` resolved a SEED object's schema slug across all apps and never checked that the seed's register lists that schema, in three places (the objects loop, the `@ref:` pre-resolution, and `seedData`). stackiq and OpenCatalogi both ship an `organization` schema, so each app's seed organisations hit the other's required fields and failed ("NOT NULL" on `table_23_109`); on a fresh install no organisations landed. Fix: `seedSchemaIsForeign()` skips, with a warning, a seed whose schema is not in its register's list and belongs to another app.
