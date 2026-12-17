---
name: occ-upgrade-is-the-only-thing-that-runs-a-repair-step
description: "decidiq's supersession migrations had never been executed; forcing an occ upgrade produced 18 repair warnings across five of them, none of which any test, gate or CI check had ever seen"
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-09-05T20:33:22.396Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Thirteen supersession migrations merged into decidiq across 2026-09-05, each
green on `composer check:strict`, PHPUnit, 83 hydra gates and a 49-check CI
suite. **None of them had ever been run.**

An `occ upgrade` ran them for the first time and emitted **18 repair warnings**
across five migrations:

```
7  Failed to migrate a consultation   deadline '2026-02-16' is not date-time
                                      agendaItem 'rondvraag' is not a uuid
6  Failed to migrate a record         schema slug "member-onboarding" is not
                                      carried by register "decidiq"
2  Failed to fold an integrity policy required property (governanceBody) missing
2  Failed to apply a question-hour configuration   required property (name) missing
1  Failed to migrate a commitment     goal 'goal-amsterdam-...' is not a uuid
```

🔑 **A repair step runs at `occ upgrade` and essentially nowhere else.** There is
no `occ` command for one, unit tests exercise the class not the wiring, and the
step reports failure through `$output->warning()`, which **does not fail the
upgrade**. So a migration can be registered, shipped, and silently do nothing
for as long as nobody upgrades.

## How to actually run them

Bumping `<version>` in `appinfo/info.xml` is what makes `occ upgrade` do
anything (that is also what [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]'s gate-110 enforces). On a
bind-mounted dev instance the bump alone takes the instance to
`needsDbUpgrade: true` and **503 on every page** until the upgrade runs.

⚠️ **Check `appstoreenabled` is `false` first** — see
[[occ-upgrade-overwrites-bind-mounted-app-source]]. Afterwards, realign with
`occ config:app:set <app> installed_version --value=<the shipped version>`
rather than leaving the instance ahead of its source.

## The recurring bug shape in the migrations themselves

Two of the five write **a slug where the target declares `format: uuid`**, and
one writes **a date where the target declares `date-time`**. The migrations
resolve references through a helper, and where the referenced row does not exist
the helper returns the slug unchanged — which then fails validation at save.
That is the same family as [[retiring-a-schema-has-six-places-to-follow-it]].

## Was unresolved, now answered (kept for the disproved hypothesis)

Fragment `88-*.json`'s schemas were absent from the instance (404) while
fragments 75, 79, 81, 82 and 83 were all present (200). Tested and **disproved**:
the register row's `version` is not the gate — bumping `0.13.0` to `0.14.0`
moved what `openregister:descriptors:list` reports and created no schemas.

The import version is `info.version + '+frag.' + md5(fragmentSignature)`, so a
new fragment should change it and force a re-import.

✅ **ANSWERED below** — it was not the signature at all. Left here because the
disproved hypothesis is the useful part: the register row's `version` looks like
the gate and is not.

## Resolved 2026-09-06: 18 warnings to 0, and what each one was

The "unresolved" note above is now answered. Fragment 88's schemas were absent
because they declared **`list` in a schema-level `authorization` block**, and
OpenRegister's **importer** rejects the whole schema for it. Measured: 404 for
as long as `list` was present, **200 the moment it was removed**, nothing logged
either way.

🔑 `list` IS a canonical action in `PermissionHandler` — for **evaluating** a
permission. The importer is a different thing. Checking the evaluator and
concluding the declaration is safe is the wrong instrument, and I made exactly
that argument in the PR that introduced it. The tree already said so: 33 schemas
declare `read`, one declares `create`, **none** declares `list`. When every
existing example avoids something, that is evidence, not an oversight.

The other four causes, all of the same family — *a value copied across is not a
value the target accepts*:

| shape | example |
|---|---|
| reference not in the hand-written `REFERENCES` map | `goal` slug into a `format: uuid` property |
| date where date-time is declared | `deadline: "2026-02-16"` |
| partial patch sent with `uuid:` | OpenRegister validates the WHOLE object, so the omitted required property fails |
| **a carried enum** | `advice-issued` and `swearing-in` are not in the target's enum |

**The durable fix is to stop maintaining the list.** The target schema already
declares `format: uuid` plus `$ref`, so `ReadsLegacyRows::coerceToTarget()`
reads that. The hand-written map had been corrected four times before and was
still missing seven entries.

⚠️ Two traps in writing that helper, both caught by unit tests, not review:
**resolving twice** (`uuid-of-uuid-of-gemeenteraad`; invisible in production
where the first pass yields a real uuid) and **merging the shipped schema
shallowly** when the app deep-merges — the merged `Consultation` came back with
1 property instead of 26, so the coercion silently coerced nothing. See
[[a-whole-second-timestamp-cannot-order-events-in-the-same-second]].

## The same step also held ten pairs that could never have run

`RenameDutchDecidiqValues::VALUE_MAP` carried a `stepType` block of **ten**
Dutch→English pairs. Not one could ever have rewritten anything, for the reason
above: that step rewrites by **database column**, and `stepType` lives inside the
`steps` array of an object payload.

It planned nothing, rewrote nothing, and reported success.

🔑 **A value map that looks handled is worse than an empty one.** Nobody
re-checks a mapping that is already written down. The tell is cheap: ask whether
the key is a real column (`information_schema.columns`), and if it is nested in
an array or JSON blob, it belongs in an object-level repair step that reads the
rows.

Two things that only surfaced once the pairs moved:

- four of the ten (`exit-bevestiging`, `groepen-intrekken`,
  `lidmaatschap-beeindigen`, `persoonsgegevens-notitie`) belong to the LEAVING
  schema, and the object-level step was single-schema — it had never looked
  there.
- a two-hop rename (`beediging` → `swearing-in` → `installation`) must collapse
  to one hop. An instance holding the Dutch value never saw the intermediate,
  and hopping through it passes the row through a state no schema accepts.
