---
name: the-seed-required-schema-list-is-a-slug-renames-ninth-hiding-place
description: planninq's e2e never ran because ci-seed.sh still required the old slug after #575 renamed it; the seed exits before Playwright starts, so every spec reports as not run
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

planninq's E2E leg did not fail. **It never ran.**

    [ci-seed] schemas present: [… 'plannedTimeEntry', 'project', 'projectPhase', 'task' …]
    ##[error]Planninq schemas missing after import: ['timeEntry']
    ##[error]Seed command failed with exit 1: bash apps/planninq/tests/e2e/ci-seed.sh

Read those two lines together: the schema imported fine, under the name it now
has. planninq#575 renamed `timeEntry` → `plannedTimeEntry` (three apps declared
one; a schema slug is global per organisation and `SchemaMapper::find()` matches
`LOWER(slug)`), and `tests/e2e/ci-seed.sh`'s required-schema list still asked for
the old name.

🔑 **`tests/e2e/ci-seed.sh`'s required list is a hiding place a slug rename has**,
and the one that costs the most: the seed exits **before** Playwright starts, so
every spec reports as NOT RUN rather than as failing. The leg looks like one
broken seed instead of a suite that never executed.

🔑 The rename itself was careful — a repair step in BOTH `<post-migration>` and
`<install>`, because the import matches on (application, slug) and its
not-found branch CREATES a second schema, orphaning every existing entry
silently. It just missed this one list.

🔑 pipelinq's `timeEntry` references are unit-test FIXTURE KEYS
(`timeEntry_schema`), self-contained, and were not affected. humaniq owns the
slug, so nothing there moved.

## It happened THREE times in one afternoon (2026-09-05)

| app | rename | what it missed |
|---|---|---|
| planninq | `timeEntry` → `plannedTimeEntry` (#575) | `ci-seed.sh` required list |
| buildiq | `agent` → `buildAgent` (#686) | `ci-seed.sh` required list, **and 5 unit tests** |
| decidiq | (earlier) `skip-demo-data` → `skip-example-set` | the seed's POST, answering 404 for weeks |

buildiq's is the fullest example. #686 shipped a repair step in both
`<post-migration>` and `<install>`, explained why the import's not-found branch
would orphan every existing row — and left `lib/` correct while five unit tests
and the seed still named the old slug. PHPUnit was red on all six cells and the
E2E suite never ran.

🔑 **A cross-app collision rename leaves the OTHER app's slug alone, and one
assertion usually depends on that.** buildiq's `FlowAndAgentExportBundler` has a
fallback that reads *hermiq's* register, filtered on `agent` — hermiq's slug.
Renaming it made the fallback look for a schema hermiq does not have. A blind
find-and-replace ships that; the test caught it.

🔑 **The grep list for a slug rename:** the descriptor, `register.d/` fragments,
the repair step, `ci-seed.sh`'s required list, unit-test fixtures and fakes,
e2e specs, and any sibling app that reads the slug across registers.

Related: [[renaming-a-schema-slug-has-nine-hiding-places]],
[[the-schema-slug-is-not-the-seed-key]].
