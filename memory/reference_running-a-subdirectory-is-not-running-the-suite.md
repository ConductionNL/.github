---
name: running-a-subdirectory-is-not-running-the-suite
description: Verifying a repair-step change with phpunit on tests/Unit/Repair/ passed 118 green and merged a PR that broke 13 tests elsewhere in the same app.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T18:02:20.011Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Renaming a schema slug touches a repair step, so I verified it with
`phpunit tests/Unit/Repair/` — **118 tests, exit 0** — plus phpcs, phpstan,
psalm and phpmd, all clean. Merged it.

The rename also changed the slug that thirteen tests elsewhere in the app use
to key their `ObjectService` stubs: `['Mandate' => [...]]`. Those live in
`tests/Unit/Lifecycle/` and `tests/Unit/Service/`, which the scoped run never
loaded. shillinq's `development` went red on a change that reported green four
different ways.

🔑 **The blast radius of a rename is never the directory you edited.** A slug,
a config key, a schema name: anything keyed by STRING is reachable from any
test in the app, and none of the static tools can see it — phpcs, phpstan and
psalm were all green on the same tree. Only the whole suite finds it.

🔑 **Scope the run to the app, not to the change.** `phpunit tests/Unit/` costs
minutes and 5,015 tests here. `phpunit tests/Unit/Repair/` costs seconds and
tells you almost nothing about a string rename.

⚠️ The gates do not cover this either. Full hydra-gates was 76 PASS on the same
commit. A green gate run is not a green test run.

The tell, if you want a cheap pre-check before the full suite:
`grep -rn "'<oldSlug>'" tests/` — that one line would have listed all thirteen.

Sibling lessons: [[collecting-a-spec-is-not-running-it]] (collecting a spec is not running it) and
[[read-the-exit-code-not-the-summary-line]] (read `$?`, not the summary). This is the third shape of the same
family: a green run that measured the wrong thing.
