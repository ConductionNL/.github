---
name: or-aggregation-dialect-silently-discarded
description: "x-openregister-aggregations/calculations are validated wrong and silently discarded on the current OR build — even Meeting's \"proven\" quorum aggregations don't run; the log is the only tell"
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-19T11:09:55.156Z
  hub: or-gotchas
  visibility: public
---

# OR's aggregation/calculation dialect is silently discarded (platform-wide)

Found 2026-08-19 during decidesk organisation-goals apply. Declaring
`x-openregister-aggregations`/`x-openregister-calculations` on a schema
produces NO computed fields on this OpenRegister build; the annotation is
dropped at register-load with only a `nextcloud.log` warning. Three-layer
cause (all in openregister/):

1. `AggregationAnnotationValidator` checks a filter's field names against
   the **declaring** schema's properties, not the **target** schema's — so
   any cross-schema filter key (`goal`, `meeting`, `lifecycle`) is "unknown
   field" and the whole annotation is discarded.
2. `CalculationAnnotationValidator` does not recognise the `mul` operator.
3. `MagicMapper` silently discards computed fields not also declared under
   `properties` ("They are NOT stored anywhere").

**The kicker:** Meeting's own `quorumPercentage`/`actionItemCount` — the
pattern every design doc cites as "already proven in production" — fails
identically (same log lines for `schema "meeting"`). A cited-as-proven
declarative pattern can be dead platform-wide with zero test failing;
**grep `nextcloud.log` for `annotation on schema` after any re-import.**

Also learned: OR's seed importer (`ImportHandler::importSeedDataObjects`)
is **create-only, idempotent by slug** — patching an existing seed object's
fields in a register fragment is inert on any instance that already
imported it; only fresh installs pick it up. Verify seed-data changes with
fresh objects, not re-imports.

Two more OR quirks from the same wave (appointment-decision-type apply):
- **A nested `$ref` inside an array-of-objects 403s on direct writes**
  (`candidates[].person` → `"Unresolved reference: schema:///Person#"`)
  even with a valid UUID; top-level `$ref` fields resolve fine. Inherited
  unchanged from Voordracht.kandidaten — pre-existing, not a regression.
- **The seed importer stores `$ref` values as raw slug strings**, not
  resolved UUIDs, register-wide (e.g. `amends: "motie-duurzaamheid-2025"`).
  UI reference-resolution that expects UUIDs will show raw slugs for
  seeded data.

Follow-up: OR-side fix belongs in the decidesk Back to Six cross-repo wave
([[decidesk-back-to-six]]).

- 5 Oct 2026, learniq: OR computed 49 calculations across 25 schemas on every save and discarded them, because they were not declared under `properties`. The "undeclared property" warning per operation grew a throwaway instance's log to 28 GB.
- learniq #1716 declared all 49, and openregister #4318 now logs the warning once per request.
- After declaring calculations, run `occ openregister:rematerialise-calculations <register> <schema>` before filters on those values find older data.
