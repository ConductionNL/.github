---
name: a-permission-declared-in-two-places-and-read-in-only-one
description: "dossiq's manifest declares permission on both menu entries and page entries; only the menu half was ever read, so four admin-only pages were served to any account that typed the URL"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-defects-behind-green
  visibility: public
---

🔴🔥**`permission` WAS DECLARED IN TWO PLACES IN THE MANIFEST AND READ IN ONE.**

- On a **`menu[]`** entry it hides the link. `CnAppNav` reads it, `App.vue`
  supplies the list, and a unit spec guards it. **That half worked.**
- On a **`pages[]`** entry the v2 schema calls it *"the permission identifier
  required to view this page"*. **Nothing read it.**

So `/settings/integrations` was hidden from an ordinary account's navigation and
then **served that same account** eleven integration rows and seven links into
the admin settings page. Three more admin surfaces were open the same way.

🔑 **The nav being correct is what made it invisible.** Anyone checking "can a
non-admin see this?" by looking at the menu got the right answer. The URL was
never the thing being tested.

## ⚠️ It had never once run

The spec lives in `chromium-instance-state`, a project with
`dependencies: ['chromium']`, and Playwright **skips a dependent project whole
while its dependency has any failure**. The base was red all day, so it never
executed. It ran for the first time and failed immediately →
[[the-e2e-suite-outgrew-its-own-global-timeout]].

**A red base does not delay those tests, it makes them unmeasurable, and their
skip reads as coverage.** Clearing the base failure took passing from ~303 to
333 and surfaced this.

⚠️ The same run also showed the test itself **inherited the admin session**, so
even had it run it might have proved nothing → the fix needed BOTH halves.
Related shape: [[a-permission-filter-that-fails-open-on-an-empty-list]].

## Fleet state, measured 2026-09-10 (launchpad#589)

Closed in launchpad: the route was ungated, the nav filter failed open, and the
menu entries named a **URL path where a route name was required**. The
predecessor's code was sound; its spec could not fail in four separate ways and
CI found a fifth.

🔑 **14 of the 21 fleet apps compute the same always-empty list, and NONE of
them declares a `permission` on any entry or page.** Nothing is exposed today.
The first app that declares a gate gets it **silently ignored** — so this reads
as clean on every sweep and turns into a hole the day someone uses the feature.
Check the reader, not the declarations.

The library guard (nextcloud-vue 2.43.0) is real but has three measured limits:
it **fails open on an empty list** (a no-op in every app but dossiq), it is
**render-only** so a forbidden `type:"detail"` page still fetches the schema and
the object it refuses to show, and its **getter-provide does not track the
prop**, so an async permissions load never reaches it.
