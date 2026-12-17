---
name: retiring-a-schema-has-six-places-to-follow-it
description: A decidiq schema rename or fold is only half-done at the fragment — six other places hold references, and none of them fails loudly.
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

Twelve schema retirements in decidiq, 2026-09-05. The fragment marking
`active:false` is the visible half. These are the six that are not, each of which
bit at least once:

1. **The register's own `schemas` list** in `decidesk_register.json`. A new slug
   missing there throws "schema not carried by register" — which a repair step
   catches and downgrades to a warning nobody reads.
2. **`$ref` targets on OTHER schemas.** Only LIVE ones matter: a retired schema
   pointing at a retired schema harms nothing. Check with
   `grep -rn '"\$ref": *"<slug>"' lib/Settings/`.
3. **Property names inside those refs.** I wrote `commitment` where the schema
   declares `originCommitment`; that ADDS a property and leaves the real
   reference dangling. Verify the patched keys against the source's real
   property list before writing.
4. **Manifest widgets AND their `rowRoute`/`viewAllRoute`.** gate-55 catches
   dangling routes and layout cells; nothing catches a widget whose SCHEMA moved
   but whose route did not, or vice versa. A dashboard KPI needs both halves.
5. **`src/menu-layout.json`.** `check:nav-ceiling` only asks whether every
   declared entry is placed, never whether every rule still has an entry. Seven
   stale relocations accumulated silently; `tests/vitest/menuLayoutIsCurrent.spec.js`
   now checks the other direction.
6. **The example sets**, including the `objectCount` in each descriptor, which
   the setup wizard SHOWS. `testNoExampleSetSeedsARetiredSchema` guards the first;
   `testExampleSetsCountTheirOwnObjects` the second.

🔑 **Slugs referenced by another seed must be ≤36 characters.** A reference column
holds 36 and OpenRegister DROPS the referring object rather than erroring.
Prefixing converted slugs broke twelve at once.

🔑 **A rename carries the authorization block or it widens access** →
[[a-schema-rename-can-silently-widen-access]]. The count moves +1 per
rename, never +2.

Related: [[renaming-a-schema-slug-has-nine-hiding-places]],
[[gate-106-cross-app-schema-slug]].
