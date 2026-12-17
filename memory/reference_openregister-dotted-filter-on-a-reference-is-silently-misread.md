---
name: openregister-dotted-filter-on-a-reference-is-silently-misread
description: "OpenRegister object search has no forward relation filter: a dotted key like `subsidieaanvraag.case=<uuid>` on a uuid property is read as `subsidieaanvraag IN (<uuid>)`, returning an empty list with no error; `_related` only filters rows pointing AT the object (17 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: or-gotchas
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-17T07:53:44.846Z
  visibility: public
---

Screens round 12, 17 Oct 2026: dossiq board DqSubsidie needed the decisions (subsidieBeschikking) of a case, but those records point at the subsidy application, not at the case. Library lane L30 found that OpenRegister's object search:
- supports `_related[schema][fk]` only in the reverse direction (records whose property points AT the object);
- reads a dotted key such as `subsidieaanvraag.case=<caseUuid>` on a uuid property as `subsidieaanvraag IN ('<caseUuid>')`. That is the wrong column, so the result is an empty list, with no error and no warning.

**Why:** an empty list looks exactly like "this case has no decisions". A manifest using the dotted filter passes every check and silently shows nothing.

**How to apply:** never filter through a reference with a dotted key. Since openregister #4678 (17 Oct 2026) use the forward filter `_referenced[<targetSchema>][<localProperty>][<field>]=value` (flat key in a manifest filter, e.g. `{"_referenced[subsidieAanvraag][subsidieaanvraag][case]": "@objectId"}`), which applies the target schema's read rule inside the subquery. On an older OpenRegister, point the list at records that carry the case uuid themselves, or add that reference. When a filtered list comes back empty, test the same filter against a record you know matches. Same family as [[the-instrument-answers-about-something-adjacent]].

- 18 Oct 2026: the `_referenced` filter from #4678 never worked on a real Nextcloud install: it wrote its subquery table name into raw SQL WITHOUT Nextcloud's `oc_` table prefix, so every request using it failed with HTTP 500 (DqSubsidie Beschikkingen and Voorschotten tabs). The first fix, #4682, misread the cause as "the target schema's table does not exist yet" and made a missing table mean "no matches" (kept: skipping the filter would have leaked unfiltered rows). The real fix is #4684 (merged 18 Oct), with a test that runs the filter against a real database with prefixed table names; the earlier tests only compared SQL text, which is why they passed. Use #4684 or later; possible MariaDB column-quoting issue left unverified (our instances run Postgres).
