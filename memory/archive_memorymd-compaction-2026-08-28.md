---
name: memorymd-compaction-2026-08-28
description: "MEMORY.md detail trimmed 2026-08-28"
metadata:
  type: reference
  node_type: memory
  hub: hub_history
  visibility: public
---
# MEMORY.md detail trimmed 2026-08-28

The index passed its load limit again. Every link survived; the explanatory
clauses below were cut from the index and are kept verbatim here. The linked
reference file is always the fuller account — this is only what the index
itself used to say.

- **ci-concurrency**: a 4-min fleet poll SMEARS (53, then 78);
  `job.started_at..completed_at` counts cancelled-while-QUEUED jobs that never
  ran (442). Only STEP intervals measure execution → 61.
- **empty-sweep**: sparse checkout materialised 0 test files; `gh search code`
  indexes DEFAULT branches, not `development`.
- **declarations-vs-feature**: "0 of 20 declare `support`" is correct AND the
  modal ships everywhere (default-on).
- **narrow-predicate**: "declares no schemas", exit 0, 3 apps written off.
- **merged-early**: closing it stops `synchronize`, so my 4 fix commits got NO
  CI and development took the feature red. Read the RUN list, not the check list.
- **warn-not-check**: FOUR breaks in one gate, each hiding the next (script in
  no release tag · wrong lookup path · missing gate WARNS · lock predates it) —
  enabled in 0/21 apps, never ran. A GREEN job is not proof its gate RAN: read
  the verdict AND the input. The gate reads `report.json`, NOT source comments.
  Count VIOLATIONS, not skips.
- **check-state-lies**: a stale QUEUED duplicate per name (group by name, take
  latest `started_at`); `status:in_progress` WITH `conclusion:success` for 2.7h;
  `gh pr view --json` is GRAPHQL and its budget is separate (poll via REST);
  `gh run rerun` refuses yet reports queued — only `run_attempt` proves it.
- **audit-vendor**: a docker-owned stale vendor invented 2 CVEs; `--locked`
  (what CI resolves from) was clean. Check the INTEGRATION branch's gate before
  fixing a local repro.
- **appstore-downgrade**: read `/api/v1/apps.json`; a renamed `<id>` needs a new
  cert.
- **icon-fallback**: a wrong name draws a question mark; the tell is SEVERAL
  entries drawing the SAME glyph. Count DISTINCT svg paths.
- **caller-concurrency**: my shared-workflow fix reached only the 8 apps
  declaring none; 13 kept cancelling (0/11 vs 7/13) and I had already called it
  fixed.
- **bare-control-param**: `?limit=200` returns 0 rows, HTTP 200. OR control
  params need `_`.
- **service-context-leak**: 4 fixes in, `setRegister()` was still open and took
  portaliq's whole public site down; pass the schema ENTITY.
- **ruleset-invisible**: it reports reviews `none` while a ruleset demands 1;
  48 green auto-merge release PRs blocked on `reviewDecision`, not on checks.
  Read `repos/{r}/rulesets`.
- **bundled-peer**: the inlined copy wins, so any bump breaks the app's BOOT and
  dompurify can never be patched. Lockfile says ONE copy, runtime says two.
- **occ-upgrade-overwrites**: nests `<app>/<app>/`, deletes tracked files AND
  the submodule `.git` pointer; 14 apps exposed, incl. openregister. Fix:
  `appstoreenabled=false`. My own dev-up.sh was a trigger.
- **build-order-chunks**: the entry survives, so it reads as a broken lazy
  import.
- **submodule-worktree-revert**: "ignoring broken ref" — my mutation check
  called a real fix unnecessary.
- **seven-apps-cannot-release**: humaniq/versioniq/planninq have NO secrets;
  keepiq/buildiq/learniq/decidiq were renamed and need a NEW cert per id.
- **first-run-overlay** sibling: a throttled login reads as WRONG CREDENTIALS.
- **jira**: 83 checks compared the dump to ITSELF.
