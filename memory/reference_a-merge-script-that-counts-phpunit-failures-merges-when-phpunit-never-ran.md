---
name: a-merge-script-that-counts-phpunit-failures-merges-when-phpunit-never-ran
description: "The thematiq coordinator's merge.sh compared PHPUnit failures by name against a baseline; when another session's disk cleanup emptied the clone's vendor/, PHPUnit never ran, zero failures matched, and two PRs merged with their PHP tests unrun."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  harvested_from: 80911cbc-f0f9-49ab-b078-6d4eee5993dc.md
  visibility: public
---

2026-10-04, thematiq issue programme. The landing scripts (`~/memcap-work/issues-thematiq/coord/merge.sh`,
`batch.sh`) merged a PR onto development, ran PHPUnit and vitest, and passed when the PHPUnit failures
equalled the development baseline BY NAME (19 to 25 environmental failures). The coordinator clone had
lost its `vendor/` (another session's disk cleanup emptied `vendor/` and `node_modules/` of clones it
judged idle). PHPUnit printed no summary line, the parser found no failures, "no new failures" was
true, and #1026 and #1030 merged with their PHP tests never executed. vitest, l10n and format did run.
Rerun afterwards: nothing had broken. The next day the new guard caught the same emptying before a merge.

**How to apply:** a script that diffs failures against a baseline must also require evidence that the
suite ran: the `Tests: N` / `OK (N tests` summary line present and N close to the baseline's count.
Missing summary = red. Reinstall missing `vendor/`/`node_modules/` at the start of every landing run,
because a clone used across days is not guaranteed to keep them. Same rule for any "failures equal
baseline" comparison: an empty run equals every baseline that is subtracted from it.

Related: [[a-green-suite-exits-1-without-a-coverage-driver]] [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]] [[disk-cleanup-traps]]
