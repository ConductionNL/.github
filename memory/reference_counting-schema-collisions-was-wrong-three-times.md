---
name: counting-schema-collisions-was-wrong-three-times
description: "Three independent ways a fleet schema-slug collision count comes out wrong, and the two measurements that actually agree"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T09:44:10.581Z
  hub: hub_blast-radius
  visibility: public
---

Counting cross-app schema-slug collisions gave 40, then 35, then 27, then **24**
in one session. Every drop was my scan being wrong, not the fleet changing.

**1. The descriptor KEY is not the slug.** `components.schemas` is keyed by a
name; the schema's own `slug` field is what `SchemaMapper::find()` matches
(`LOWER(slug)`). 424 schemas fleet-wide have a key that differs from their slug
— buildiq `Application` → `built-app`, learniq `Assessment` → `exam`, hermiq
`Skill` → `agentskill`, larpinq `skill` → `larping_skill`. Reading keys invented
`assessment`, `application`, `session`, `aifeature`, `skill`, `item` and `event`
as collisions. None of them were.

**2. `consolidation-clones/` holds several working copies of one app.**
`opencatalogi`, `opencatalogi-cms`, `opencatalogi-retire` are the same repo;
so are `stackiq` and `stackiq-cms`. Counting directories reports an app
colliding with itself. Strip `-(cms|retire)$` and take one clone per app.

**3. Fragments must be merged onto the monolith that DECLARES schemas.**
`register.d/*.json` fragments overlay by key. Merging them onto a mock register
that declares none CREATES schemas from the fragment keys, with the bare key as
slug — which is how larpinq's already-namespaced `skill`/`item`/`event` came
back as collisions. Skip any monolith whose `components.schemas` is empty.

## What actually agrees

Two independent methods, both run 2026-09-04:

- corrected descriptor read (slug field, one clone per app, fragments merged
  onto the schema-bearing monolith)
- **install and enable every app on one instance**, let each app's own
  `InitializeRegister` import, then read the schema rows back and group by the
  `application` column

Both land on the same set. 19 slugs appear in both; the differences are
diagnostic rather than noise:

- **live only** = retired in the descriptor but the ROW survives. The import
  unions schema ids and never removes one, so `document`, `menu`, `page`,
  `organization`, `project` were still colliding live after their descriptors
  dropped them. `occ openregister:schemas:prune-retired` is the fix, and it
  refuses while the schema still owns objects.
- **descriptor only** = one side did not enable (integriq had no vendor), or the
  other side's row came from an API import that leaves `application` unset.

⚠️ **`POST /api/configurations/import` is NOT a substitute for enabling the
app.** It does not set `application` and under-links schemas — humaniq and
shillinq linked zero. It is fine for asking "what slug does this descriptor
yield" (it uses the real ImportHandler) and useless for attribution.

See [[a-fragment-keyed-on-the-title-overlays-nothing]] for the related trap where
the fragment names a schema that does not exist.
