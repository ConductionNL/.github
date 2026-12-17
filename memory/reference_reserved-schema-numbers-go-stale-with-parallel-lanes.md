---
name: reserved-schema-numbers-go-stale-with-parallel-lanes
description: "Handing nextcloud-vue manifest schema version numbers out ahead to parallel library lanes fails: PRs merge in another order and development passes reserved numbers; give the number at ready-to-merge time as development + 1 (16-17 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-17T07:05:58.113Z
  visibility: public
---

Screens round 12 (16-17 Oct 2026): with seven nextcloud-vue lanes I reserved schema numbers 2.103.0-2.122.0 ahead in ~/memcap-work/screens/round6/schema-versions.md. PRs then merged in a different order (#1697 landed 2.108.0 first), so #1706 found development already above its 2.103.0 and every lower reservation went stale; each needed a renumber, a conflict merge (schema version, hash ledger, version test) and a CI rerun.

**Why:** the schema version on development must only go up, and merge order is decided by which PR finishes first, not by when it was planned.

**How to apply:** give a schema number only when a PR is ready to merge (touched specs green, docs regenerated): development's current + 1, or the next above any number given out but not yet merged. The merge queue lands one PR at a time, so numbers stay in order.

**Sequel, 17 Oct:** numbers given at ready time still cascade. Every schema PR touches the same three spots (the version line, the hash ledger, the version test), so each merge makes every other open schema PR conflict, and its hash goes stale too, because the merged schema now carries the other PR's keys. #1713 (2.118.0) merging put #1731, #1734 and #1736 into conflict within minutes; lanes that resolve in parallel only conflict again after the next merge. Resolve AND merge schema PRs strictly in number order: the coordinator pings the next lane only when the one ahead has merged, and that lane re-records its hash. Non-schema PRs keep flowing through the queue in between. Related: [[a-promotion-conflicts-until-the-merge-base-moves]].

**Second sequel, 17 Oct:** resolving those conflicts by script loses tests. L32 kept "my side plus development's comment lines" in the version-test hunk, and so dropped a test #1713 had added in that same hunk ("accepts nav.searchPlaceholder", lost in #1731, restored in #1754). After any schema-conflict merge, count the test titles in tests/schemas/app-manifest-v2.schema.spec.js against both parents; never keep only one side of a hunk that adds tests.

**Third sequel, 17 Oct:** "no schema change" claims need checking against the enums. #1705 (flowRuns), #1750 (endpoint), #1755 (search) and #1756 (users) all said no schema number was needed, but `config.entitySource` is an enum (flows, tasks), so dossiq pages using the new sources failed manifest validation after 2.96.0 shipped. A lane claiming "no schema change" must grep the schema for the key it extends, and say whether it is an enum. Fixed by folding all four values into the next schema PR in the order (#1736) instead of adding another number.

**First sighting, 9-11 Oct 2026 (round6, schema 2.67.0 to 2.84.0):** the same conflict hit lanes #1398/#1399/#1401/#1438/#1436. Extra mechanics: when a lane resolves the schema conflict by taking development's side of the schema, hash ledger and spec test, it DROPS its own key (e.g. `searchPlaceholder`); re-add it by hand, then set the version with the repo's `setver.sh` and re-record with `npm run update:manifest-schema-hash`. Every harness/e2e PR also edits App.vue's one-line `components:` list, so each merge conflicts with the next; keep every name. A lane asking for a number (G5 for formEyebrow, R for headerPill countFrom) waits until the coordinator confirms the previous number merged.
